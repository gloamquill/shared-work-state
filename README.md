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

Long projects outlive a single context window. When you switch sessions, compact a conversation, or move from Claude Code to Codex and back, the new agent usually:

- re-asks questions you already answered,
- redoes work that is already finished,
- quietly reopens decisions you already made, or
- drifts away from what you actually asked for.

**Shared Work State** fixes this with a tiny, agent-agnostic protocol: four Markdown files plus a shared `AGENTS.md`, owned by whichever agent is currently doing the work. No server, no database, no sync tool. Everything lives in your repo and is versioned by Git.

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

Each turn, the active agent asks itself one question:

> *If I don't write this down, will the next agent misread the goal, redo work, violate a decision, or lose an important result?*

If **no** → it just answers, without reading files or announcing "nothing to update".
If **yes** → it reads only the affected file(s) and updates them once.

Read priority keeps context lean: **INTENT** always → **DECISIONS** when relevant → **STATE / LEADS** only with a concrete reason.

## Install

### Claude Code — plugin marketplace (recommended)

No clone needed, and it updates in place:

```text
/plugin marketplace add vesperadriangray-source/shared-work-state
/plugin install shared-work-state@shared-work-state
```

Update later with:

```text
/plugin marketplace update shared-work-state
```

The same works from your shell with `claude plugin marketplace add …` / `claude plugin install …`. Once installed, the skill is available as `/shared-work-state:shared-work-state`.

### Claude Code — manual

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

For a single project, copy it to `<project>/.claude/skills/` instead. It is then available as `/shared-work-state`.

### Codex

```bash
cp -r shared-work-state/skills/shared-work-state ~/.codex/skills/
```

### Requirements

- The skill itself is pure Markdown — nothing to install.
- The **optional** hook runtime needs Python 3.10+ (standard library only).

## Usage

Start it explicitly in a project:

```text
/shared-work-state
```

On first use the agent creates `AGENTS.md`, `CLAUDE.md` and `docs/work-state/` from the bundled templates, merging into any existing project rules rather than overwriting them.

If you haven't enabled it, the agent may *suggest* it for a large, multi-session project — and will wait for your answer. Quick one-off questions never trigger it, and once you decline it won't ask again for that project.

Handy phrases while working:

| You say | The agent does |
|---|---|
| "update state" | Updates `STATE.md` and commits the related changes (never pushes). |
| "where are we?" | Summarizes current work, confirmed decisions, and the next step. |
| "don't record this turn" | Skips record keeping for this turn only. |
| "check X" | Reviews only the scope you named, logs findings to `LEADS.md`, and fixes nothing until you decide. |

> [!NOTE]
> The skill's instructions and templates are written in Simplified Chinese. Agents follow them fine regardless of the language you chat in.

## The four records

| File | Keeps | Rules |
|---|---|---|
| **INTENT.md** | Goal, end state, hard constraints, the user's own words, key agent replies | User quotes are append-only and dated. The top three fields change only with user confirmation. Agent suggestions are never treated as user intent. |
| **DECISIONS.md** | Decisions the user explicitly confirmed | Context, decision, rationale, rejected options, cost of reversal. Old entries are never rewritten — a new entry supersedes them. |
| **STATE.md** | Done (with sources), in progress, next steps, unverified assumptions | Overwritten to reflect *current* state. "Verified" requires evidence or a reproducible method. |
| **LEADS.md** | Findings from reviews the user asked for | Type (issue / question / suggestion), blocking or not, location, why it matters, how to verify. Stays "unchecked" until the user rules on it. |

**Decision protection:** confirmed decisions are treated as constraints. An agent may ask to reopen one *only* if its rationale is proven false, it violates INTENT, or it has an irreversible cost that was never shown to the user — and it asks only once.

## Optional hooks

Without hooks, the skill relies on the agent's own judgment each turn. If you want a safety net, `scripts/runtime.py` implements an **opt-in** hook protocol for both Claude Code and Codex:

- `UserPromptSubmit` opens a turn and injects a reminder plus a ready-to-run `mark` command.
- `Stop` lets the turn end once the agent has marked it `updated`, `no_change`, `skipped` or `failed`; otherwise it asks for **at most one** continuation.
- `SessionStart` / `PostCompact` remind the agent to re-read INTENT.

```bash
python skills/shared-work-state/scripts/runtime.py hook --project "/abs/path/to/project" --client claude
```

Nothing is enabled by installing the skill. Hooks run only when the project contains `.shared-work-state/config.json` with `{"enabled": true}` and you register them in your client yourself. The runtime never edits your documents, calls a model, runs Git or touches the network, and it fails open. See [`references/hooks.md`](skills/shared-work-state/references/hooks.md) for the full protocol.

## Design principles

- **Agent-agnostic.** Claude Code and Codex are peers; you choose which one leads.
- **Share outcomes, not reasoning.** Records hold intent, results and evidence, never chain-of-thought.
- **Quiet by default.** No "nothing to update" chatter, no extra file reads, no maintenance sub-agents.
- **User owns decisions.** Agents never confirm on your behalf, never widen scope, and never store passwords or tokens.
- **Plain files + Git.** Git records what changed; STATE records what the agent claims. Compare the two.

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

Issues and pull requests are welcome.

## License

[MIT](LICENSE)
