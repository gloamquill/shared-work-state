---
name: shared-work-state
description: Create and maintain shared work records that carry across sessions and across AI agents. Run it when the user invokes it explicitly or the project rules already enable it. If it is not enabled yet but the project is large and likely to need several sessions or a hand-off to another AI, ask first and wait for consent. Do not trigger it for ordinary one-off questions, and do not ask again once the user has declined.
---

# Shared work records

Codex and Claude Code are peers; the user chooses which one leads. This applies to code, research, environment tuning and organizing ideas. Share intent, results and evidence, not internal reasoning. The lead agent maintains the records itself and does not start a separate maintenance sub-agent.

## Enabling and limits

- Run this after the user invokes it explicitly or once the project rules enable it. Otherwise, when the collaboration need in the description applies, pause, give a short reason and ask. Wait for the answer and write nothing before it. If the user declines for a project, do not ask again unless they raise it.
- AGENTS.md and CLAUDE.md stay in the project root. The four records live in `docs/work-state/` by default, with supporting material in its `sources/` folder. The four file names below are relative to that records directory and do not change with the working directory. Sub-tasks of the same project can share it; unrelated projects keep separate records. Never write records into the skill's install directory. If the user picks another records directory, update the entry rules and the script arguments to match.
- "Don't record this turn" skips only this turn. When the user forbids all file writes, do not write the runtime marker either. Keeping records does not authorize editing the work being reviewed, applying fixes or widening the task.
- Do not install ai-memory, sync tools or hooks, and do not turn on automatic review or automatic session sync. Move existing records only when the user explicitly asks; keep their history and update the paths, and never migrate them on your own.
- Read the [setup guide](references/initialize.md) and use the [templates](assets/templates/) only on first creation or when files are missing. Normal upkeep loads neither.

## Read on demand

At the start of work, read the project rules and understand INTENT. If there is a Git repository, look at recent commits and uncommitted changes; a repository with no history does not block work. Do not repeat these start-up steps every turn.

1. INTENT has the highest priority and sets the main line. Read its latest content on every hand-off between conversations or between AIs.
2. DECISIONS comes second. Look up the relevant active entries when the user asks or the task touches a decision. Superseded entries are read only when the user asks to trace history, verify the original rationale or resolve a conflict; they are no longer applied.
3. STATE is for resuming a task, restating progress or checking results; LEADS is for reviews the user asked for, tracking leads or organizing history. Do not load them without a clear reason.

Within one session, reuse the context you already have. After a resume or compaction, re-read within the scope above only if information is missing. Before writing, read the latest relevant part of the target file and check for updates from other agents so you never overwrite newer content; there is no need to re-read every document along the way.

## Daily upkeep: judge once, update when needed

Finish the main work first. Before each reply, judge from the current context: **If this is not written down, will the next agent misread the goal, redo work, violate a decision, or lose an important result or its evidence?**

- **Nothing changed**: just reply. Do not read files, run scripts or report "no update needed" for the sake of this check.
- **Something changed**: read and update only the files concerned, handling all of this turn's changes together. If something is already recorded and has not changed, do not check or write it again. In long tasks, record each important milestone as you reach it rather than saving it all for the end.
- Do not change dates, pad entries or rewrite the four files just to leave a trace, and do not treat tidying the records as new progress on the work. Cite existing evidence by path, link or short summary instead of copying it in.

| File | What it keeps and how to write it |
|---|---|
| INTENT | Purpose, end state, hard constraints, the user's own words and the key points of model replies. Append new requests or preferences verbatim; changing the top three fields needs user confirmation. Replies keep only hand-off points, never full answers or whole blocks of research material, and never count as user intent or constraints. A user quote and the reply in the same turn share one YYYY-MM-DD-NN number; the number increases within the day and the reply names who gave it. Never rewrite past quotes, and never harden exploratory ideas or inferences into requirements. |
| STATE | Done items with sources, work in progress and where it stopped, next steps, unverified assumptions. Overwrite to reflect the current state, keep unfinished items that still apply, and note the date and who updated it. "Verified" needs evidence or a reproducible method; never record a plan as a result. |
| DECISIONS | Only important decisions the user explicitly confirmed: number, status, background, decision, rationale at the time, rejected options and why, cost of reversal. Write "unknown" for what is unknown and never invent it. Old entries keep their text; a new entry supersedes them and the old one gets the note "superseded by D-xxx". |
| LEADS | Only leads produced by reviews the user asked for: number, source and scope, type, what it blocks, location, content and impact, how to verify, status and reason. Unverified leads stay unchecked and the user rules on the outcome. Append only; record each status change with its date, reason and evidence. |

When the user has to decide, ask and wait; never confirm on their behalf. Never record passwords or tokens. If a write fails, say so plainly and do not claim the records are in sync. Do not narrate upkeep in daily work; mention it briefly only at hand-offs, important changes or failures.

## Reviews and decision protection

Review only within the scope the user names, and say what was not reviewed. Check LEADS first and do not raise leads that were already ruled out. Give a small number of leads ranked by importance; list one too many rather than filtering for the user in advance. Mark each as issue / question / suggestion, whether it blocks and what, where it is, why it matters and how to verify it. Do not fix anything on your own.

Active confirmed decisions are constraints: do not judge their merits or propose alternatives. Ask to reopen one only when its rationale at the time is shown to be false, it violates an INTENT constraint, or it has an irreversible or costly-to-reverse consequence that was never shown before. Ask only once, give the basis, the evidence and the consequence of keeping the decision, and let the user decide without changing anything yourself. Rarely reading a file does not make its known constraints optional; a conflict between INTENT and a decision is handled the same way.

## Hand-off and optional hooks

When the user says "update state", update STATE and commit the related changes, with nothing unrelated and no automatic push. If that fails, give the reason and what is left uncommitted. When the user asks for a recap, check STATE and the relevant decisions, then state the current work, what has been confirmed and the next step; if they do not match, correct them before moving on.

Without hooks installed, do not run the marker script, simulate hooks or query runtime state. Once hooks are installed and this turn's runtime instruction arrives, write one result marker after normal upkeep (including when nothing needed updating), without running a second round of upkeep judgment. Read the [hook protocol](references/hooks.md) only then or while troubleshooting the integration. A continuation never changes the task's authorization or decides anything for the user.
