# Local runtime protocol (not installed)

Python 3.10+, standard library only. The script does not edit business documents, call a model, install configuration or run Git.
The AI is responsible for understanding and maintaining the records; the script only manages markers and outputs continuation requests the client understands.

## Enabling

Saving the skill files enables no hooks. Wiring them up later is a separate step:

1. Create `.shared-work-state/config.json` in the project root with `{"enabled": true}`. If the file is missing or the value is false, the hook returns `{}` and creates no runtime files. This configuration and the runtime markers are kept apart from the business records in `docs/work-state/`.
2. Add `/.shared-work-state/runtime/` to the project's `.gitignore` so runtime markers are never committed.
3. Register synchronous command hooks in the client, using absolute paths for Python, the script and the project root. Do not configure them to block on failure or to run asynchronously; a 3-second timeout is suggested. Keep any existing client configuration.

This file is integration guidance, not client configuration that loads automatically. The package has not created the project configuration above or changed any client setting.

## Entry point

All hooks share one command, and the client passes the event JSON on stdin. `--client` is `codex` or `claude`:

```text
python runtime.py hook --project "PROJECT_ROOT" --client codex
```

| Event | Behavior |
|---|---|
| SessionStart | Reminds the agent to read the skill, the project rules and INTENT; other records are consulted as the task needs. Does not start a new turn. |
| PostCompact | Restores the same on-demand reading reminder without clearing markers or the continuation count. |
| UserPromptSubmit | Creates this turn's cycle and injects the upkeep reminder plus a ready-to-run mark command. |
| Stop | Lets the turn end if there is a valid marker; otherwise saves the continuation state first, then returns one continuation request. |
| Interrupt (Codex) | Marks the turn as skipped without restarting work. |
| StopFailure (Claude) | Records the failure and disallows a continuation; the client may ignore this event's output. |

`--project` is always the project root, where AGENTS.md / CLAUDE.md live; by default the records are in its `docs/work-state/`. If the user picks another location, pass `--records-dir "PATH_RELATIVE_TO_PROJECT_ROOT"`, or an absolute path inside the project. It does not follow the hook's cwd. The injected mark command carries the same records path. Never pass the records directory as `--project`, and do not create duplicate configuration in subdirectories. After changing the records location, use consistent arguments from the next turn on.

Only the main session is handled; events that include an agent_id are skipped. In this first version each session processes input in order, and overlapping turns within one session are not supported. Different clients, projects and sessions are stored separately. This is not a concurrent-edit lock for the four business documents; the current lead agent still writes those.

## Turns and duplicate protection

- Codex uses `session_id + turn_id`, Claude uses `session_id + prompt_id`. If a field is missing, the hook lets the turn through and reports it, without guessing or parsing conversation logs. The client version must actually provide these fields.
- The first input creates a random cycle. Repeats of the same native turn reuse that cycle; a new turn cannot write a marker with an old cycle.
- Codex's Stop may submit the reason as a new prompt. The script reuses the cycle, keeping its continuation state, only when the input exactly equals the continuation prompt it issued this turn. It never scans for keywords to detect continuations.
- `stop_hook_active=true` on Stop is a second release condition. If a client changes its continuation input and does not provide this field, fix the adapter first; do not claim loop protection is guaranteed.
- The continuation flag is written before the request is output. Repeated Stops, a failed continuation, or a Stop after the process exits never trigger repeated requests.
- `SessionStart` / `PostCompact` do not clear markers. Only new user input starts a new upkeep cycle; after the user cancels, the next genuinely new input starts normally.

## Markers

Write the marker only after the current AI has finished its upkeep judgment. Do not run a new round of upkeep judgment, and do not start a separate upkeep or review sub-agent. Use the session/cycle injected this turn; never guess or reuse an old turn. While waiting for the user's answer, only organize known information and do not advance unauthorized work; the same applies to continuations. A marker is only a statement of completion, not a content audit. Report upkeep failures or hook faults truthfully.

The AI uses the command injected this turn, replacing RESULT with one of the values below, and never builds the session/cycle itself:

| Value | Meaning |
|---|---|
| updated | Upkeep was needed and was written successfully. |
| no_change | The judgment is done and none of the four files needed changes. |
| skipped | The user explicitly skipped recording this turn. |
| failed | Upkeep failed and must not pass as success; at most one continuation is offered. |

Status query (read-only):

```text
python runtime.py status --project "PROJECT_ROOT" --client codex --session "SESSION_ID"
```

Markers are stored under the project root in `.shared-work-state/runtime/PROJECT_HASH/CLIENT/SESSION_HASH.json`, keeping only the current turn for each session. User prompts, conversation text and business results are never stored.
Writes use a short-lived file lock and an atomic replace in the same directory. Lock conflicts or corrupted state are never cleared automatically, so an active session is never overwritten. On a hook fault the script exits 0, outputs a systemMessage and lets the turn through; manual mark/status failures exit 1.
Clear a session's leftover lock by hand only after confirming no process is using that session. Never reset the continuation flag of an active turn.

"Don't record this turn" allows writing the skipped runtime marker. If even runtime files must not be written, pause the corresponding hooks before submitting the input; the script does not understand natural-language prohibitions, and the input hook runs before the model reads the message. Once the model receives a strict no-write instruction it writes no marker at all; this skill never overrides the user's instructions.

## Verification and limits

Run from the skill directory:

```text
python -B -m unittest discover -s tests -v
```

The tests use temporary directories and simulated events to check: marker release, rejection of stale markers, the continuation limit, continuation matching, session isolation, concurrent Stops, faults and interrupts. The tests register no hooks and use no real conversations.
A marker written by the model is a self-report and cannot prove the summary is complete; each normal turn still costs one mark tool call. The script does not use the network and performs no automatic review.

After an actual installation, verify both clients separately: the description is discoverable, the reminder is really injected, a normal marker does not trigger a continuation, an omission triggers exactly one continuation, and a real hand-off is accurate. Until these are verified, you can only say the local protocol is tested, not that the client integration works.

Protocol references (checked 2026-11-15): [Codex Hooks](https://learn.chatgpt.com/docs/hooks), [Claude Code Hooks](https://code.claude.com/docs/en/hooks).
