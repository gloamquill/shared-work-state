# Collaboration rules (shared by Codex and Claude Code)

## Where the records live
The four records live in `docs/work-state/` under the project root, with supporting material in its `sources/` folder. INTENT.md, STATE.md, DECISIONS.md and LEADS.md below all mean the files in that directory; this does not change with the working directory.
AGENTS.md and CLAUDE.md stay in the project root. Do not create another set of project instruction files inside the records directory.

## Starting work
Read and understand INTENT.md first. Consult the other files according to the priorities below and what the current task needs. If there is a Git repository, look at the recent git log.
When the user asks for a recap, cover three things: what is being worked on now, what has been confirmed, and what comes next.

## Priorities
These priorities decide the main line of work and the order in which to consult material.
1. INTENT.md has the highest priority. Always read and understand it when handing off between conversations or between AIs.
2. DECISIONS.md comes second. Consult it only when the user asks about something it covers, or when the current task touches one of its decisions.
3. STATE.md and LEADS.md have the lowest priority. STATE.md records current progress and its sources; LEADS.md logs review leads and how each was resolved. Do not read them without a clear reason (for example resuming unfinished work, checking evidence or organizing the history).
4. The main line must follow INTENT.md.

## Daily upkeep
The current lead agent maintains the records; do not start a separate maintenance sub-agent. Before the end of each turn, judge once from the current context. If nothing changed, just answer, without extra file reads or announcements for the sake of the check. Only when something changed, read the latest relevant content of the target files and update them together. Do not reprocess what is already recorded and unchanged. In long tasks, record important milestones as they happen. Do not run the marker script unless hooks are installed.

## Files
1. INTENT.md: the user's own words are append-only and never rewritten. When the user makes a new request or states a preference, append it verbatim with the date.
   Purpose, end state and hard constraints must not change without the user's confirmation.
   Record only model replies that matter for a hand-off; they are not user intent or constraints. A reply shares the YYYY-MM-DD-NN number of the user's words in the same turn and names who replied. Numbers increase within the day, and existing quotes are never rewritten.
2. STATE.md: record finished work and its sources, work in progress, next steps and unverified assumptions.
   Do not write reasoning. Update it after finishing a piece of work. When the user says "update state", update it and commit to git.
3. DECISIONS.md: record only decisions the user explicitly confirmed, in the template's format. Never edit an old entry; supersede it with a new one.
4. LEADS.md: record the outcome of each lead (confirmed / ruled out / unchecked) and the reason.

## Confirmed decisions
Superseded entries need not be read by default. Consult them only when the user asks to trace history, verify the original rationale or resolve conflicting decisions; they are no longer applied as current decisions.
Confirmed decisions are constraints: do not judge them or propose alternatives. Ask to reopen one only when:
  a. a piece of its original rationale is shown to be false;
  b. the decision violates INTENT.md;
  c. it has an irreversible or costly-to-reverse consequence that was not shown to the user at the time.
Ask only once, with the basis, evidence and consequences. The user decides; do not change it yourself.

## When the user asks for a review
- Review only the scope the user names, and say which parts were not reviewed.
- Give a small number of leads ranked by importance. List one too many rather than filtering them for the user in advance.
- Format each as: type (issue / question / suggestion) + whether it blocks: location; why it matters; how to verify.
- Read LEADS.md before raising anything, and do not raise leads that were already ruled out.
- Do not edit anything directly; wait for the user's decision.
