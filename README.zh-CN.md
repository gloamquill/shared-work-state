<div align="center">

# Shared Work State

**在不同会话、不同 AI 之间交接工作，不再丢失上下文。**

一个适用于 Claude Code 与 Codex 的 skill：在项目里维护几份纯 Markdown 记录，<br>
让下一个会话（或下一个 AI）知道你要什么、做到哪里、哪些事已经拍板。

[![test](https://github.com/vesperadriangray-source/shared-work-state/actions/workflows/test.yml/badge.svg)](https://github.com/vesperadriangray-source/shared-work-state/actions/workflows/test.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white)
![Claude Code](https://img.shields.io/badge/Claude%20Code-plugin-D97757)
![Codex](https://img.shields.io/badge/Codex-skill-111111)

[English](README.md) · [繁體中文](README.zh-TW.md) · **简体中文**

</div>

---

## 目录

- [为什么需要](#为什么需要)
- [工作方式](#工作方式)
- [安装](#安装)
- [使用](#使用)
- [四份记录](#四份记录)
- [可选 Hooks](#可选-hooks)
- [设计原则](#设计原则)
- [开发](#开发)
- [许可证](#许可证)

## 为什么需要

项目一做久，一个上下文窗口就装不下了。换个会话、压缩一次上下文，或者在 Claude Code 和 Codex 之间来回切换，接手的 AI 很容易：

- 重问你已经回答过的问题；
- 重做已经完成的工作；
- 悄悄推翻你已经做过的决定；
- 偏离你真正的要求。

Shared Work State 的做法很简单：让每个 AI 读同一组笔记，并负责把它保持最新。笔记是四份 Markdown 记录加一份共用的 `AGENTS.md`，谁在干活就由谁维护。不用服务器、数据库或同步工具，文件就放在你的仓库里，每次改动 Git 都记得下来。

## 工作方式

```text
your-project/
├── AGENTS.md              # Codex 与 Claude Code 共用规则
├── CLAUDE.md              # @AGENTS.md（保留已有内容）
└── docs/work-state/
    ├── INTENT.md          # ★ 目的、终态、硬约束、用户原话
    ├── DECISIONS.md       # 用户明确确认的决策
    ├── STATE.md           # 已完成／进行中／下一步／未验证假设
    ├── LEADS.md           # 检查发现的线索及处理结果
    └── sources/           # 参考资料
```

每次回复前，当前的 AI 先问自己一句：

> *如果不记下来，下次接手会不会误解目标、重复工作、违背决定，或丢失重要成果与证据？*

答案是不会，就直接回复，不去翻文件，也不专门说“没有要更新”。答案是会，就只读受影响的文件，一次改完。

读取有固定顺序，上下文才不会膨胀。INTENT 每次必读；任务涉及已做的决定时才查 DECISIONS；STATE 和 LEADS 要有具体理由才打开。

## 安装

### Claude Code 插件市场（推荐）

不用 clone，更新也是原地完成：

```text
/plugin marketplace add vesperadriangray-source/shared-work-state
/plugin install shared-work-state@shared-work-state
```

要更新时：

```text
/plugin marketplace update shared-work-state
```

在终端里用 `claude plugin marketplace add …` 和 `claude plugin install …` 效果一样。装好后用 `/shared-work-state:shared-work-state` 调用。

### Claude Code 手动安装

把 skill 文件夹复制到个人 skills 目录：

```bash
git clone https://github.com/vesperadriangray-source/shared-work-state.git
cp -r shared-work-state/skills/shared-work-state ~/.claude/skills/
```

```powershell
# Windows (PowerShell)
git clone https://github.com/vesperadriangray-source/shared-work-state.git
Copy-Item -Recurse shared-work-state\skills\shared-work-state "$HOME\.claude\skills\"
```

只想在某个项目里用，就改为复制到 `<项目>/.claude/skills/`。两种装法都用 `/shared-work-state` 调用。

### Codex

```bash
cp -r shared-work-state/skills/shared-work-state ~/.codex/skills/
```

### 环境要求

- skill 本身就是 Markdown，不用再装别的。
- Hook 脚本是可选的，需要 Python 3.10 以上，只用标准库。

## 使用

在项目里开启：

```text
/shared-work-state
```

第一次用时，AI 会按内置模板创建 `AGENTS.md`、`CLAUDE.md` 和 `docs/work-state/`。项目原本就有规则的话，会合并进去，不会覆盖。

还没开启时，如果项目很大、看起来要跨好几次会话，AI 可能会提议开启，然后等你回答。临时的问答不会触发。你拒绝过一次，同一个项目就不会再问。

工作中可以这样说：

| 你说 | AI 会 |
|---|---|
| “更新现状” | 更新 `STATE.md` 并提交相关变更（不会自动 push）。 |
| “复述一下进度” | 说明当前工作、已确认事项和下一步。 |
| “这轮不记录” | 仅本轮跳过记录。 |
| “检查 X” | 只检查指定范围，线索记入 `LEADS.md`，你决定前不会动手修改。 |

## 四份记录

| 文件 | 保存内容 | 规则 |
|---|---|---|
| **INTENT.md** | 目的、终态、硬约束、用户原话、模型回应要点 | 原话只追加并注明日期；顶部三项须用户确认才能修改；模型建议不作为用户意图。 |
| **DECISIONS.md** | 用户明确确认的决策 | 背景、决策、当时依据、否决方案、反悔成本。旧条目不改写，以新条目取代。 |
| **STATE.md** | 已完成（附来源）、进行中、下一步、未验证假设 | 覆盖为*当前*状态；“已验证”须附证据或可复现方法。 |
| **LEADS.md** | 用户要求检查产生的线索 | 类型（issue / question / suggestion）、是否阻塞、位置、为什么要紧、如何核实；用户裁定前保持“未查”。 |

已确认的决策就是约束。AI 只有在三种情况下能请求重开：当时的依据被证实是错的、和 INTENT 冲突，或者有用户当时没看到的不可逆代价。即便如此，也只提一次。

## 可选 Hooks

没有 Hooks 时，要不要记录全看 AI 每轮自己判断。想多一层保险的话，`scripts/runtime.py` 提供一套要手动开启的 Hook 协议，Claude Code 和 Codex 都能用：

- `UserPromptSubmit` 建立本轮并注入提醒和可直接执行的 `mark` 命令。
- `Stop`：AI 已标记 `updated`、`no_change`、`skipped` 或 `failed` 就放行；没标记的话要求补跑一次，不会更多。
- `SessionStart` / `PostCompact` 提醒 AI 重读 INTENT。

```bash
python skills/shared-work-state/scripts/runtime.py hook --project "/abs/path/to/project" --client claude
```

装了 skill 不会开启任何 Hook。要先在项目里放一个内容为 `{"enabled": true}` 的 `.shared-work-state/config.json`，再自己到客户端注册，Hook 才会运行。脚本不改你的文档、不调用模型、不执行 Git、不联网，出错时直接放行。完整协议在 [`references/hooks.md`](skills/shared-work-state/references/hooks.md)。

## 设计原则

- Claude Code 和 Codex 地位相同，谁主导由你决定。
- 记录只放意图、成果和证据，推理过程不放。
- 维护时不出声：不说“没有要更新”，不多读文件，也不为维护另开子智能体。
- 决定由你做。AI 不替你确认、不扩大范围，也不记密码或令牌。
- Git 记录实际改了什么，STATE 记录 AI 说它做了什么，两边可以互相核对。

## 开发

```text
.
├── .claude-plugin/          # marketplace.json + plugin.json
└── skills/shared-work-state/
    ├── SKILL.md             # skill 本体
    ├── assets/templates/    # AGENTS / INTENT / STATE / DECISIONS / LEADS
    ├── references/          # 首次创建说明 + Hook 协议
    ├── scripts/runtime.py   # 可选 Hook 脚本（仅标准库）
    └── tests/               # 使用模拟事件的单元测试
```

运行测试：

```bash
python -B -m unittest discover -s skills/shared-work-state/tests -v
```

欢迎提交 Issue 和 Pull Request。

## 许可证

[MIT](LICENSE)
