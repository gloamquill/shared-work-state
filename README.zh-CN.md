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

长期项目往往跨越多个上下文窗口。换会话、压缩上下文，或在 Claude Code 与 Codex 之间切换时，新的 AI 常常会：

- 重问你已经回答过的问题；
- 重做已经完成的工作；
- 悄悄推翻你已经做过的决定；
- 偏离你真正的要求。

**Shared Work State** 用一套极小、不绑定特定 AI 的约定解决这个问题：四份 Markdown 记录加一份共用的 `AGENTS.md`，由当前负责工作的 AI 维护。不需要服务器、数据库或同步工具，一切都在你的仓库里，由 Git 做版本管理。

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

每轮结束前，当前 AI 只问自己一个问题：

> *如果不记下来，下次接手会不会误解目标、重复工作、违背决定，或丢失重要成果与证据？*

**不会** → 直接回答，不为此读文件，也不播报“无需更新”。
**会** → 只读取并更新相关文件，一次集中处理。

读取优先级让上下文保持精简：**INTENT** 必读 → **DECISIONS** 相关时查 → **STATE / LEADS** 有明确理由才读。

## 安装

### Claude Code — 插件市场（推荐）

无需 clone，可原地更新：

```text
/plugin marketplace add vesperadriangray-source/shared-work-state
/plugin install shared-work-state@shared-work-state
```

之后更新：

```text
/plugin marketplace update shared-work-state
```

也可以在终端用 `claude plugin marketplace add …` / `claude plugin install …`。安装后通过 `/shared-work-state:shared-work-state` 调用。

### Claude Code — 手动安装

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

只想用于单个项目，就复制到 `<项目>/.claude/skills/`。之后通过 `/shared-work-state` 调用。

### Codex

```bash
cp -r shared-work-state/skills/shared-work-state ~/.codex/skills/
```

### 环境要求

- skill 本身是纯 Markdown，无需安装任何东西。
- **可选**的 Hook 脚本需要 Python 3.10+（仅标准库）。

## 使用

在项目中显式启用：

```text
/shared-work-state
```

首次使用时，AI 会按内置模板创建 `AGENTS.md`、`CLAUDE.md` 和 `docs/work-state/`；已有项目规则会合并，不会覆盖。

尚未启用时，如果项目规模较大、预计跨多次会话，AI 可能会**询问**是否启用，并等待你的答复。临时问答不会触发；你拒绝后，同一项目不再询问。

常用说法：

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

**决策保护**：已确认的决策视为约束。只有当时依据被查证为假、违反 INTENT，或存在此前未向用户展示的不可逆后果时，AI 才能请求重开，而且只提一次。

## 可选 Hooks

没有 Hooks 时，skill 依靠 AI 每轮自行判断。如果想多一层保障，`scripts/runtime.py` 为 Claude Code 和 Codex 实现了一套**需主动启用**的 Hook 协议：

- `UserPromptSubmit` 建立本轮并注入提醒和可直接执行的 `mark` 命令。
- `Stop`：AI 已标记 `updated`、`no_change`、`skipped` 或 `failed` 即放行；否则**最多**要求补跑一次。
- `SessionStart` / `PostCompact` 提醒 AI 重读 INTENT。

```bash
python skills/shared-work-state/scripts/runtime.py hook --project "/abs/path/to/project" --client claude
```

安装 skill 不会启用任何 Hook。只有项目内存在 `.shared-work-state/config.json` 且为 `{"enabled": true}`，并由你自行在客户端注册后才会运行。脚本不修改文档、不调用模型、不执行 Git、不联网，故障时放行。完整协议见 [`references/hooks.md`](skills/shared-work-state/references/hooks.md)。

## 设计原则

- **不绑定特定 AI**。Claude Code 与 Codex 地位对等，由你决定谁主导。
- **共享成果，不共享推理**。记录只存意图、成果与证据，不存思考过程。
- **默认安静**。不播报“无需更新”、不额外读文件、不另开维护子智能体。
- **决定权在用户**。AI 不替你确认、不扩大范围、不记录密码或令牌。
- **纯文件 + Git**。Git 记录实际变更，STATE 记录 AI 的自述，两者可以对照。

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
