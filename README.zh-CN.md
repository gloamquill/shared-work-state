<div align="center">

# Shared Work State

**在不同会话、不同 AI 之间交接工作，不再丢失上下文。**

一个适用于 Claude Code 与 Codex 的 skill：在项目里维护几份纯 Markdown 记录，<br>
让下一个会话（或下一个 AI）知道你要什么、做到哪里、哪些事已经拍板。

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
- [语言版本](#语言版本)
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
├── AGENTS.md              # 共用规则，Codex 会自动读取
├── CLAUDE.md              # @AGENTS.md，让 Claude Code 读同一份规则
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

## 语言版本

skill 有两个版本，规则完全相同，区别只在 AI 读到的指令和生成的记录用哪种语言。两个版本的 skill 名称都是 `shared-work-state`，所以只装其中一个。

| 版本 | 插件名称 | skill 文件夹 |
|---|---|---|
| English | `shared-work-state` | [`plugins/shared-work-state/skills/shared-work-state`](plugins/shared-work-state/skills/shared-work-state) |
| 简体中文 | `shared-work-state-zh` | [`plugins/shared-work-state-zh/skills/shared-work-state`](plugins/shared-work-state-zh/skills/shared-work-state) |

## 安装

### Claude Code 插件市场（推荐）

不用 clone，更新也是原地完成：

```text
/plugin marketplace add gloamquill/shared-work-state
/plugin install shared-work-state-zh@shared-work-state
```

想用英文版，就改装 `shared-work-state@shared-work-state`。

要更新时：

```text
/plugin marketplace update shared-work-state
```

在终端里用 `claude plugin marketplace add …` 和 `claude plugin install …` 效果一样。

### Claude Code 手动安装

把其中一个版本的 skill 文件夹复制到个人 skills 目录：

```bash
git clone https://github.com/gloamquill/shared-work-state.git
cp -r shared-work-state/plugins/shared-work-state-zh/skills/shared-work-state ~/.claude/skills/
```

```powershell
# Windows (PowerShell)
git clone https://github.com/gloamquill/shared-work-state.git
Copy-Item -Recurse shared-work-state\plugins\shared-work-state-zh\skills\shared-work-state "$HOME\.claude\skills\"
```

只想在某个项目里用，就改为复制到 `<项目>/.claude/skills/`。想用英文版，把路径里的 `plugins/shared-work-state-zh` 换成 `plugins/shared-work-state`。

### Codex

Codex 会在 `~/.agents/skills/`（所有项目）和仓库里的 `.agents/skills/`（仅限该项目）查找 skill。把其中一个版本复制过去：

```bash
git clone https://github.com/gloamquill/shared-work-state.git
mkdir -p ~/.agents/skills
cp -r shared-work-state/plugins/shared-work-state-zh/skills/shared-work-state ~/.agents/skills/
```

```powershell
# Windows (PowerShell)
git clone https://github.com/gloamquill/shared-work-state.git
New-Item -ItemType Directory -Force "$HOME\.agents\skills" | Out-Null
Copy-Item -Recurse shared-work-state\plugins\shared-work-state-zh\skills\shared-work-state "$HOME\.agents\skills\"
```

也可以让 Codex 内置的安装器代劳：

```text
$skill-installer install https://github.com/gloamquill/shared-work-state/tree/main/plugins/shared-work-state-zh/skills/shared-work-state
```

Codex 会自动加载新的 skill，没出现的话重启一次。

### 环境要求

- skill 本身就是 Markdown，不用再装别的。
- Hook 脚本是可选的，需要 Python 3.10 以上，只用标准库。

## 使用

### 在项目里开启

| 客户端 | 输入 |
|---|---|
| Claude Code（插件安装） | `/shared-work-state-zh:shared-work-state` |
| Claude Code（手动安装） | `/shared-work-state` |
| Codex | `$shared-work-state`（或从 `/skills` 选） |

英文版的插件名称没有 `-zh`，所以在 Claude Code 里是 `/shared-work-state:shared-work-state`。

第一次用时，AI 会按内置模板创建 `AGENTS.md`、`CLAUDE.md` 和 `docs/work-state/`。项目原本就有规则的话，会合并进去，不会覆盖。

之后就不用再手动调用。Codex 会自己读 `AGENTS.md`，Claude Code 通过 `CLAUDE.md` 读到同一份规则，所以每次开新会话，两边都按同样的规则做事。

还没开启时，如果项目很大、看起来要跨好几次会话，AI 可能会提议开启，然后等你回答。临时的问答不会触发。你拒绝过一次，同一个项目就不会再问。

### 常用指令模板

在 Claude Code 和 Codex 里用法一样：

| 目的 | 示例 |
|---|---|
| 开始一个项目 | `/shared-work-state`（或 `$shared-work-state`）`建立共享记录。目标是三月前把账务服务迁移到 Postgres。` |
| 保存进度 | `更新现状` |
| 新会话接续 | `我们做到哪了？先从共享记录复述一下再继续。` |
| 交接给另一个 AI | `我要换到 Codex 了，确认 STATE 和 INTENT 都是最新的。` |
| 记录决定 | `决定：保留 REST，不做 GraphQL。记下来。` |
| 要求检查 | `检查 src/billing/ 里有没有危险的假设。记成线索，不要改。` |
| 跳过一轮 | `这轮不记录。` |

一个典型的交接流程：你在 Claude Code 里工作，说一句“更新现状”，关掉会话；在同一个仓库打开 Codex，问“我们做到哪了？”。Codex 会读 `AGENTS.md`，再读 INTENT 和 STATE，从同一个地方接着做。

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

装了 skill 不会开启任何 Hook，要完成下面三步才会运行。脚本不改你的文档、不调用模型、不执行 Git、不联网，出错时直接放行。完整协议在 [`references/hooks.md`](plugins/shared-work-state-zh/skills/shared-work-state/references/hooks.md)。

1. 在项目根目录创建 `.shared-work-state/config.json`，内容为 `{"enabled": true}`。
2. 把 `/.shared-work-state/runtime/` 加进项目的 `.gitignore`。
3. 按下面的示例在客户端注册 Hook。路径都用绝对路径，`SKILL_DIR` 换成 skill 的安装位置，`PROJECT_ROOT` 换成项目根目录。

### Claude Code

写在项目的 `.claude/settings.json`（或 `~/.claude/settings.json`）：

```json
{
  "hooks": {
    "SessionStart":     [{ "hooks": [{ "type": "command", "command": "python \"SKILL_DIR/scripts/runtime.py\" hook --project \"PROJECT_ROOT\" --client claude", "timeout": 3 }] }],
    "PostCompact":      [{ "hooks": [{ "type": "command", "command": "python \"SKILL_DIR/scripts/runtime.py\" hook --project \"PROJECT_ROOT\" --client claude", "timeout": 3 }] }],
    "UserPromptSubmit": [{ "hooks": [{ "type": "command", "command": "python \"SKILL_DIR/scripts/runtime.py\" hook --project \"PROJECT_ROOT\" --client claude", "timeout": 3 }] }],
    "Stop":             [{ "hooks": [{ "type": "command", "command": "python \"SKILL_DIR/scripts/runtime.py\" hook --project \"PROJECT_ROOT\" --client claude", "timeout": 3 }] }],
    "StopFailure":      [{ "hooks": [{ "type": "command", "command": "python \"SKILL_DIR/scripts/runtime.py\" hook --project \"PROJECT_ROOT\" --client claude", "timeout": 3 }] }]
  }
}
```

### Codex

写在项目的 `.codex/hooks.json`（或 `~/.codex/hooks.json`）。Codex 要你先用 `/hooks` 审核并信任之后，才会执行。

```json
{
  "hooks": {
    "SessionStart":     [{ "hooks": [{ "type": "command", "command": "python \"SKILL_DIR/scripts/runtime.py\" hook --project \"PROJECT_ROOT\" --client codex", "timeout": 3 }] }],
    "PostCompact":      [{ "hooks": [{ "type": "command", "command": "python \"SKILL_DIR/scripts/runtime.py\" hook --project \"PROJECT_ROOT\" --client codex", "timeout": 3 }] }],
    "UserPromptSubmit": [{ "hooks": [{ "type": "command", "command": "python \"SKILL_DIR/scripts/runtime.py\" hook --project \"PROJECT_ROOT\" --client codex", "timeout": 3 }] }],
    "Stop":             [{ "hooks": [{ "type": "command", "command": "python \"SKILL_DIR/scripts/runtime.py\" hook --project \"PROJECT_ROOT\" --client codex", "timeout": 3 }] }],
    "Interrupt":        [{ "hooks": [{ "type": "command", "command": "python \"SKILL_DIR/scripts/runtime.py\" hook --project \"PROJECT_ROOT\" --client codex", "timeout": 3 }] }]
  }
}
```

接好之后，两边都要实际试一次：提醒有出现、正常的一轮不会补跑、漏了维护只补跑一次。

## 设计原则

- Claude Code 和 Codex 地位相同，谁主导由你决定。
- 记录只放意图、成果和证据，推理过程不放。
- 维护时不出声：不说“没有要更新”，不多读文件，也不为维护另开子智能体。
- 决定由你做。AI 不替你确认、不扩大范围，也不记密码或令牌。
- Git 记录实际改了什么，STATE 记录 AI 说它做了什么，两边可以互相核对。

## 开发

```text
.
├── .claude-plugin/marketplace.json     # 列出两个版本
└── plugins/
    ├── shared-work-state/              # 英文版
    │   ├── .claude-plugin/plugin.json
    │   └── skills/shared-work-state/
    │       ├── SKILL.md
    │       ├── assets/templates/       # AGENTS / INTENT / STATE / DECISIONS / LEADS
    │       ├── references/             # 首次创建说明 + Hook 协议
    │       ├── scripts/runtime.py      # 可选 Hook 脚本（仅标准库）
    │       └── tests/                  # 使用模拟事件的单元测试
    └── shared-work-state-zh/           # 简体中文版，结构相同
```

在 skill 文件夹里运行测试：

```bash
cd plugins/shared-work-state-zh/skills/shared-work-state
python -B -m unittest discover -s tests -v
```

修改规则时，两个版本要一起改，保持同步。欢迎提交 Issue 和 Pull Request。

## 许可证

[MIT](LICENSE)
