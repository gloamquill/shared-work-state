<div align="center">

# Shared Work State

**Hand work between sessions and AI agents without losing the plot.**

A Claude Code / Codex skill that keeps a small set of plain-Markdown records in your repo,<br>
so the next session (or the next AI) knows what you want, what's done, and what's already been decided.

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white)
![Claude Code](https://img.shields.io/badge/Claude%20Code-plugin-D97757)
![Codex](https://img.shields.io/badge/Codex-skill-111111)
[![Stars](https://img.shields.io/github/stars/gloamquill/shared-work-state?style=flat)](https://github.com/gloamquill/shared-work-state/stargazers)

**English** · [繁體中文](README.zh-TW.md) · [简体中文](README.zh-CN.md)

</div>

---

## Contents

- [Why](#why)
- [How it works](#how-it-works)
- [Editions](#editions)
- [Install](#install)
- [Usage](#usage)
- [The four records](#the-four-records)
- [Optional hooks](#optional-hooks)
- [Design principles](#design-principles)
- [Development](#development)
- [License](#license)

## Why

A long project rarely fits in one context window. Switch sessions, compact the conversation, or hand the work from Claude Code to Codex and back, and the next agent tends to:

- re-ask questions you already answered,
- redo work that is already finished,
- quietly reopen decisions you already made, or
- drift away from what you actually asked for.

Shared Work State gives every agent the same small set of notes to read and keep current: four Markdown files and a shared `AGENTS.md`. Whichever agent is doing the work owns them. There's no server, database or sync tool; the files sit in your repo and Git tracks every change.

## How it works

```text
your-project/
├── AGENTS.md              # shared rules; Codex reads it natively
├── CLAUDE.md              # @AGENTS.md, so Claude Code reads the same rules
└── docs/work-state/
    ├── INTENT.md          # ★ goal, end state, hard constraints, user's own words
    ├── DECISIONS.md       # decisions the user explicitly confirmed
    ├── STATE.md           # done / in progress / next / unverified assumptions
    ├── LEADS.md           # review findings and how each was resolved
    └── sources/           # supporting material
```

Before it replies, the active agent asks one question:

> *If I don't write this down, will the next agent misread the goal, redo work, violate a decision, or lose an important result?*

If the answer is no, it just replies. It doesn't open any files or announce that nothing changed. If the answer is yes, it reads only the files affected and updates them in one pass.

Reading follows a fixed order so context stays small. INTENT is always read. DECISIONS is checked when the task touches one. STATE and LEADS are opened only when there's a concrete reason.

## Editions

The skill comes in two editions with identical rules. Pick the language you want the agent's instructions and the generated records to be in. Install only one of them, since both use the skill name `shared-work-state`.

| Edition | Plugin name | Skill folder |
|---|---|---|
| English | `shared-work-state` | [`plugins/shared-work-state/skills/shared-work-state`](plugins/shared-work-state/skills/shared-work-state) |
| 简体中文 | `shared-work-state-zh` | [`plugins/shared-work-state-zh/skills/shared-work-state`](plugins/shared-work-state-zh/skills/shared-work-state) |

## Install

### Claude Code plugin marketplace (recommended)

Nothing to clone, and updates happen in place:

```text
/plugin marketplace add gloamquill/shared-work-state
/plugin install shared-work-state@shared-work-state
```

For the Chinese edition, install `shared-work-state-zh@shared-work-state` instead.

To update:

```text
/plugin marketplace update shared-work-state
```

From a shell, `claude plugin marketplace add …` and `claude plugin install …` do the same thing.

### Claude Code, manual install

Copy one edition's skill folder into your personal skills directory:

```bash
git clone https://github.com/gloamquill/shared-work-state.git
cp -r shared-work-state/plugins/shared-work-state/skills/shared-work-state ~/.claude/skills/
```

```powershell
# Windows (PowerShell)
git clone https://github.com/gloamquill/shared-work-state.git
Copy-Item -Recurse shared-work-state\plugins\shared-work-state\skills\shared-work-state "$HOME\.claude\skills\"
```

To use it in one project only, copy it to `<project>/.claude/skills/` instead. For the Chinese edition, replace `plugins/shared-work-state` with `plugins/shared-work-state-zh` in the path.

### Codex

Codex looks for skills in `~/.agents/skills/` (all projects) and in `.agents/skills/` inside a repository (that project only). Copy one edition there:

```bash
git clone https://github.com/gloamquill/shared-work-state.git
mkdir -p ~/.agents/skills
cp -r shared-work-state/plugins/shared-work-state/skills/shared-work-state ~/.agents/skills/
```

```powershell
# Windows (PowerShell)
git clone https://github.com/gloamquill/shared-work-state.git
New-Item -ItemType Directory -Force "$HOME\.agents\skills" | Out-Null
Copy-Item -Recurse shared-work-state\plugins\shared-work-state\skills\shared-work-state "$HOME\.agents\skills\"
```

You can also ask Codex's built-in installer to fetch it:

```text
$skill-installer install https://github.com/gloamquill/shared-work-state/tree/main/plugins/shared-work-state/skills/shared-work-state
```

Codex picks up new skills automatically. Restart it if the skill doesn't show up.

### Requirements

- The skill is plain Markdown, so there's nothing else to install.
- The optional hook runtime needs Python 3.10 or newer, standard library only.

## Usage

### Turn it on in a project

| Client | What to type |
|---|---|
| Claude Code (plugin) | `/shared-work-state:shared-work-state` |
| Claude Code (manual install) | `/shared-work-state` |
| Codex | `$shared-work-state` (or pick it from `/skills`) |

The first time, the agent creates `AGENTS.md`, `CLAUDE.md` and `docs/work-state/` from the bundled templates. If the project already has rules, it merges into them instead of overwriting.

After that you don't need to invoke it again. Codex reads `AGENTS.md` on its own, and Claude Code reads it through `CLAUDE.md`, so both agents follow the same rules in every new session.

Without an explicit start, the agent may suggest turning it on for a large project that will span several sessions, then wait for your answer. One-off questions never trigger it. Say no once and it won't ask again in that project.

### Prompts you can use

These work the same in Claude Code and Codex:

| Goal | Example prompt |
|---|---|
| Start a project | `/shared-work-state` (or `$shared-work-state`) `Set up shared records. The goal is to migrate the billing service to Postgres by March.` |
| Save progress | `update state` |
| Resume in a new session | `Where are we? Recap from the shared records before continuing.` |
| Hand off to another AI | `I'm switching to Codex. Make sure STATE and INTENT are current.` |
| Record a decision | `Decision: we keep REST and drop the GraphQL idea. Record it.` |
| Ask for a review | `Check src/billing/ for risky assumptions. Log leads, don't fix anything.` |
| Skip one turn | `Don't record this turn.` |

A typical hand-off: you work in Claude Code, say `update state`, close the session, open Codex in the same repo and ask `Where are we?`. Codex reads `AGENTS.md`, then INTENT and STATE, and continues from the same point.

## The four records

| File | Keeps | Rules |
|---|---|---|
| **INTENT.md** | Goal, end state, hard constraints, the user's own words, key agent replies | User quotes are append-only and dated. The top three fields change only with user confirmation. Agent suggestions are never treated as user intent. |
| **DECISIONS.md** | Decisions the user explicitly confirmed | Context, decision, rationale, rejected options, cost of reversal. Old entries stay as written; a new entry supersedes them. |
| **STATE.md** | Done (with sources), in progress, next steps, unverified assumptions | Overwritten to reflect *current* state. "Verified" requires evidence or a reproducible method. |
| **LEADS.md** | Findings from reviews the user asked for | Type (issue / question / suggestion), blocking or not, location, why it matters, how to verify. Stays "unchecked" until the user rules on it. |

Confirmed decisions work as constraints. An agent can ask to reopen one in three cases only: its rationale turns out to be false, it conflicts with INTENT, or it carries an irreversible cost the user never saw. Even then it asks once.

## Optional hooks

Without hooks, record keeping depends on the agent's judgment each turn. For a safety net, `scripts/runtime.py` provides an opt-in hook protocol that works with Claude Code and Codex:

- `UserPromptSubmit` opens a turn and injects a reminder plus a ready-to-run `mark` command.
- `Stop` lets the turn end once the agent has marked it `updated`, `no_change`, `skipped` or `failed`. If not, it asks for one continuation and no more.
- `SessionStart` / `PostCompact` remind the agent to re-read INTENT.

Installing the skill turns nothing on. Hooks run only after you complete all three steps below. The runtime doesn't edit your documents, call a model, run Git or use the network, and if it fails it lets the turn through. The full protocol is in [`references/hooks.md`](plugins/shared-work-state/skills/shared-work-state/references/hooks.md).

1. In the project root, create `.shared-work-state/config.json` containing `{"enabled": true}`.
2. Add `/.shared-work-state/runtime/` to the project's `.gitignore`.
3. Register the hook in your client, as shown below. Use absolute paths, and replace `SKILL_DIR` with where the skill is installed and `PROJECT_ROOT` with the project.

### Claude Code

In `.claude/settings.json` of the project (or `~/.claude/settings.json`):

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

In `.codex/hooks.json` of the project (or `~/.codex/hooks.json`). Codex runs hooks only after you review and trust them with `/hooks`.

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

After wiring them up, test both clients for real: the reminder appears, a normal turn ends without a continuation, and a missed upkeep triggers exactly one.

## Design principles

- Claude Code and Codex are peers. You pick which one leads.
- Records keep intent, results and evidence. Reasoning stays out.
- The agent stays quiet about upkeep: no "nothing to update" messages, no extra file reads, no sub-agents just for maintenance.
- You make the decisions. Agents don't confirm anything for you, don't widen the scope, and don't store passwords or tokens.
- Git shows what actually changed and STATE shows what the agent says it did, so you can check one against the other.

## Development

```text
.
├── .claude-plugin/marketplace.json     # lists both editions
└── plugins/
    ├── shared-work-state/              # English edition
    │   ├── .claude-plugin/plugin.json
    │   └── skills/shared-work-state/
    │       ├── SKILL.md
    │       ├── assets/templates/       # AGENTS / INTENT / STATE / DECISIONS / LEADS
    │       ├── references/             # first-run setup + hook protocol
    │       ├── scripts/runtime.py      # optional hook runtime (stdlib only)
    │       └── tests/                  # unit tests with simulated hook events
    └── shared-work-state-zh/           # Simplified Chinese edition, same layout
```

Run the tests from a skill folder:

```bash
cd plugins/shared-work-state/skills/shared-work-state
python -B -m unittest discover -s tests -v
```

When you change the rules, update both editions so they stay in step. Issues and pull requests welcome.

## License

[MIT](LICENSE)
