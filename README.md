<div align="center">

# Shared Work State

**Hand work between sessions and AI agents without losing the plot.**

A Claude Code / Codex skill that keeps a small set of plain-Markdown records in your repo,<br>
so the next session (or the next AI) knows what you want, what's done, and what's already been decided.

[![test](https://github.com/vesperadriangray-source/shared-work-state/actions/workflows/test.yml/badge.svg)](https://github.com/vesperadriangray-source/shared-work-state/actions/workflows/test.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white)
![Claude Code](https://img.shields.io/badge/Claude%20Code-plugin-D97757)
![Codex](https://img.shields.io/badge/Codex-skill-111111)
[![Stars](https://img.shields.io/github/stars/vesperadriangray-source/shared-work-state?style=flat)](https://github.com/vesperadriangray-source/shared-work-state/stargazers)

**English** · [繁體中文](README.zh-TW.md) · [简体中文](README.zh-CN.md)

</div>

---

## Contents

- [Why](#why)
- [How it works](#how-it-works)
- [Install](#install)
- [Usage](#usage)
- [The four records](#the-four-records)
- [Optional hooks](#optional-hooks)
- [Design principles](#design-principles)
- [Development](#development)
- [License](#license)

## Why

A long project rarely fits in one context window. Switch sessions, compact the conversation, or hand the work from Claude Code to Codex and back, and the next agent tends to:

- re-asks questions you already answered,
- redoes work that is already finished,
- quietly reopens decisions you already made, or
- drifts away from what you actually asked for.

Shared Work State gives every agent the same small set of notes to read and keep current: four Markdown files and a shared `AGENTS.md`. Whichever agent is doing the work owns them. There's no server, database or sync tool; the files sit in your repo and Git tracks every change.

## How it works

```text
your-project/
├── AGENTS.md              # shared rules for Codex and Claude Code
├── CLAUDE.md              # @AGENTS.md (keeps your existing content)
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

## Install

### Claude Code plugin marketplace (recommended)

Nothing to clone, and updates happen in place:

```text
/plugin marketplace add vesperadriangray-source/shared-work-state
/plugin install shared-work-state@shared-work-state
```

To update:

```text
/plugin marketplace update shared-work-state
```

From a shell, `claude plugin marketplace add …` and `claude plugin install …` do the same thing. After installing, call the skill as `/shared-work-state:shared-work-state`.

### Claude Code, manual install

Copy the skill folder into your personal skills directory:

```bash
git clone https://github.com/vesperadriangray-source/shared-work-state.git
cp -r shared-work-state/skills/shared-work-state ~/.claude/skills/
```

```powershell
# Windows (PowerShell)
git clone https://github.com/vesperadriangray-source/shared-work-state.git
Copy-Item -Recurse shared-work-state\skills\shared-work-state "$HOME\.claude\skills\"
```

To use it in one project only, copy it to `<project>/.claude/skills/` instead. Either way it shows up as `/shared-work-state`.

### Codex

```bash
cp -r shared-work-state/skills/shared-work-state ~/.codex/skills/
```

### Requirements

- The skill is plain Markdown, so there's nothing else to install.
- The optional hook runtime needs Python 3.10 or newer, standard library only.

## Usage

Turn it on in a project:

```text
/shared-work-state
```

The first time, the agent creates `AGENTS.md`, `CLAUDE.md` and `docs/work-state/` from the bundled templates. If the project already has rules, it merges into them instead of overwriting.

Without that, the agent may suggest turning it on for a large project that will span several sessions, then wait for your answer. One-off questions never trigger it. Say no once and it won't ask again in that project.

Things you can say while working:

| You say | The agent does |
|---|---|
| "update state" | Updates `STATE.md` and commits the related changes (never pushes). |
| "where are we?" | Summarizes current work, confirmed decisions, and the next step. |
| "don't record this turn" | Skips record keeping for this turn only. |
| "check X" | Reviews only the scope you named, logs findings to `LEADS.md`, and fixes nothing until you decide. |

> [!NOTE]
> The skill's instructions and templates are in Simplified Chinese. Agents follow them whatever language you chat in.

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

```bash
python skills/shared-work-state/scripts/runtime.py hook --project "/abs/path/to/project" --client claude
```

Installing the skill turns nothing on. Hooks run only after you add `.shared-work-state/config.json` containing `{"enabled": true}` to the project and register them in your client yourself. The runtime doesn't edit your documents, call a model, run Git or use the network, and if it fails it lets the turn through. The full protocol is in [`references/hooks.md`](skills/shared-work-state/references/hooks.md).

## Design principles

- Claude Code and Codex are peers. You pick which one leads.
- Records keep intent, results and evidence. Reasoning stays out.
- The agent stays quiet about upkeep: no "nothing to update" messages, no extra file reads, no sub-agents just for maintenance.
- You make the decisions. Agents don't confirm anything for you, don't widen the scope, and don't store passwords or tokens.
- Git shows what actually changed and STATE shows what the agent says it did, so you can check one against the other.

## Development

```text
.
├── .claude-plugin/          # marketplace.json + plugin.json
└── skills/shared-work-state/
    ├── SKILL.md             # the skill
    ├── assets/templates/    # AGENTS / INTENT / STATE / DECISIONS / LEADS
    ├── references/          # first-run setup + hook protocol
    ├── scripts/runtime.py   # optional hook runtime (stdlib only)
    └── tests/               # unit tests with simulated hook events
```

Run the tests:

```bash
python -B -m unittest discover -s skills/shared-work-state/tests -v
```

Issues and pull requests welcome.

## License

[MIT](LICENSE)
