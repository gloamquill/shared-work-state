# 本地运行协议（尚未安装）

Python 3.10+，仅标准库。脚本不修改业务文档、不调用模型、不安装配置、不执行 Git。
AI 负责理解与维护；脚本只管理标记和输出客户端可识别的续跑请求。

## 启用边界

仅保存技能文件不会启用任何 Hook。将来接入时需单独完成：

1. 在项目根目录建立 `.shared-work-state/config.json`：`{"enabled": true}`。无此文件或值为 false 时，Hook 返回 `{}`，不建立运行文件。配置和运行标记独立于 `docs/work-state/` 中的业务记录。
2. 把 `/.shared-work-state/runtime/` 加入该项目的 `.gitignore`，不把运行标记提交到 Git。
3. 在客户端注册同步 command Hooks，使用实际 Python、脚本和项目根目录的绝对路径。不要配置失败阻塞或异步运行；建议超时 3 秒。保留已有客户端配置。

此文件只是接入说明，不是可自动加载的客户端配置。当前包没有创建上述项目配置、也没有修改任何客户端设置。

## 入口

所有 Hook 共用一个命令，事件 JSON 由客户端通过 stdin 输入。`--client` 为 `codex` 或 `claude`：

```text
python runtime.py hook --project "项目根目录" --client codex
```

| 事件 | 行为 |
|---|---|
| SessionStart | 提醒读取技能、项目规则与 INTENT；其余记录按任务需要查询，不建立新轮次。 |
| PostCompact | 恢复同样的按需读取提醒，不清除标记或补跑次数。 |
| UserPromptSubmit | 创建本轮 cycle，注入维护提醒与可直接执行的 mark 命令。 |
| Stop | 有有效标记直接放行；否则先保存补跑状态，再返回一次 continuation 请求。 |
| Interrupt（Codex） | 标记本轮跳过，不重启工作。 |
| StopFailure（Claude） | 记失败并禁止补跑；该事件输出可能被客户端忽略。 |

`--project` 始终是项目根目录，AGENTS.md / CLAUDE.md 位于这里；记录默认在其下的 docs/work-state/。用户指定其他位置时用 `--records-dir "相对项目根目录的路径"`，也可传项目内绝对路径；不随 Hook 的 cwd 变化。注入的 mark 命令携带同一记录路径。不要把记录目录传给 --project，也不在子目录重复创建配置。改变记录位置后应在新一轮开始使用一致参数。

仅处理主会话；包含 agent_id 的事件跳过。第一版每个会话按顺序处理输入，不支持同一会话重叠轮次。不同客户端、项目和会话隔离保存；这不是四份业务文档的并发编辑锁，业务文档仍由当前主力写入。

## 轮次与防重复

- Codex 使用 `session_id + turn_id`，Claude 使用 `session_id + prompt_id`；缺字段就放行并报告，不猜测、不解析对话日志。需要客户端版本实际提供这些字段。
- 首次输入建立随机 cycle。重复的同一原生轮次沿用 cycle；新轮次不能使用旧 cycle 写标记。
- Codex 的 Stop 可能把 reason 作为新 prompt 提交。脚本只在输入精确等于本轮已发出的补跑提示时沿用 cycle，并保留已补跑状态；不扫描关键词识别续跑。
- Stop 的 `stop_hook_active=true` 是另一道放行条件。若客户端改变了续跑输入且不提供此字段，必须先修正适配，不能声称防循环已保证。
- 补跑标志在输出请求前写入。重复 Stop、补跑失败或进程退出后再次 Stop，都不会反复请求。
- `SessionStart` / `PostCompact` 不清空标记。新用户输入才开始新维护周期；用户取消后下一条真正的新输入正常开始。

## 标记

当前 AI 维护判断完成后才写标记，不重新进行一轮维护判断，也不另开维护或审查子智能体。使用本轮注入的 session/cycle，不猜、不复用旧轮次。等待用户答复时仅整理已知信息，不推进未授权任务；补跑同样如此。标记只是完成声明，不是内容审计；维护失败或 Hook 故障要如实说明。

AI 使用本轮注入的命令，把 RESULT 替换为下列值，不自行构造 session/cycle：

| 值 | 含义 |
|---|---|
| updated | 需要维护且已经写入成功。 |
| no_change | 已完成判断，无需修改四份文件。 |
| skipped | 用户明确跳过本轮记录。 |
| failed | 维护失败，不能冒充成功；最多给一次补跑机会。 |

状态查询（只读）：

```text
python runtime.py status --project "项目根目录" --client codex --session "会话标识"
```

标记保存在项目根目录下的 `.shared-work-state/runtime/项目哈希/客户端/会话哈希.json`，每个会话只保留当前轮次。不保存用户提示词、对话正文或业务成果。
写入用短时文件锁及同目录原子替换；锁冲突或损坏状态不会被自动清除，以免覆盖活跃会话。Hook 故障退出 0、输出 systemMessage 并放行；手动 mark/status 失败退出 1。
只有确认没有正在使用该会话的进程时，才可手动清理它的残留锁。不要重置活跃轮次的补跑标志。

“本轮不记录”允许写 skipped 这个运行标记。若要求连运行文件也不能写，应在提交输入前暂停对应 Hook；脚本不理解自然语言禁令，输入 Hook 发生在模型理解之前。模型收到严格禁写要求后不写任何标记，不能用本技能覆盖用户要求。

## 校验与限制

```text
python -B -m unittest discover -s skills/shared-work-state/tests -v
```

测试用临时目录和模拟事件验证：标记放行、旧标记拒绝、补跑上限、续跑关联、会话隔离、并发 Stop、故障和中断。测试不注册 Hooks，不使用真实对话。
模型写下的标记是自述，不能证明摘要完整；正常轮次仍有一次 mark 工具调用的成本。脚本不联网，也没有自动审查。

实际安装后仍需分别验证两端：描述可发现、提醒确实注入、正常标记不续跑、遗漏仅补一次、真实换手准确。未完成这些验证前，只能称本地协议已测试，不能称客户端集成已跑通。

协议依据（2026-11-15 查阅）：[Codex Hooks](https://learn.chatgpt.com/docs/hooks)、[Claude Code Hooks](https://code.claude.com/docs/en/hooks)。
