"""Opt-in shared-work-state hooks. Python 3.10+, standard library only.

Never edits business documents, installs hooks, calls a model, or runs shell code.
Hook failures fail open; explicit mark/status errors return exit code 1.
"""
from __future__ import annotations

import argparse
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import shlex
import sys
import tempfile
import time
import uuid

RESULTS = {"updated", "no_change", "skipped", "failed"}
DONE = RESULTS - {"failed"}
EVENTS = {"SessionStart", "PostCompact", "UserPromptSubmit", "Stop", "Interrupt", "StopFailure"}


def identifier(value):
    if not isinstance(value, str) or not value or len(value) > 512:
        raise ValueError("missing or invalid runtime identifier")
    return value


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def atomic_write(path, data):
    fd, name = tempfile.mkstemp(prefix=".write-", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as stream:
            json.dump(data, stream, ensure_ascii=False)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(name, path)
    finally:
        if os.path.exists(name):
            os.unlink(name)


@contextmanager
def locked(path):
    """Bounded interprocess lock; never reclaim another process's lock."""
    path.parent.mkdir(parents=True, exist_ok=True)
    deadline = time.monotonic() + 0.3
    while True:
        try:
            fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
            break
        except FileExistsError:
            if time.monotonic() >= deadline:
                raise TimeoutError("runtime busy or stale lock; maintenance not enforced")
            time.sleep(0.02)
    try:
        os.close(fd)
        yield
    finally:
        path.unlink()


def context(event, message):
    return {"hookSpecificOutput": {"hookEventName": event, "additionalContext": message}}


def warning(message):
    return {"systemMessage": "shared-work-state: " + message}


class Runtime:
    def __init__(self, project, client, state_dir=None, records_dir=None):
        self.project = Path(project).resolve(strict=True)
        if not self.project.is_dir() or client not in {"codex", "claude"}:
            raise ValueError("invalid project or client")
        self.client = client
        self.records = (self.project / (records_dir or "docs/work-state")).resolve()
        if not self.records.is_relative_to(self.project):
            raise ValueError("records directory must stay inside the configured project")
        self.base = (Path(state_dir).resolve() if state_dir else
                     self.project / ".shared-work-state" / "runtime")
        self.project_key = hashlib.sha256(os.path.normcase(str(self.project)).encode()).hexdigest()

    def enabled(self):
        config = self.project / ".shared-work-state" / "config.json"
        if not config.exists():
            return False
        value = read_json(config)
        if not isinstance(value, dict) or type(value.get("enabled")) is not bool:
            raise ValueError("config requires a boolean enabled field")
        return value["enabled"]

    def path(self, session):
        key = hashlib.sha256(identifier(session).encode()).hexdigest()
        return self.base / self.project_key / self.client / (key + ".json")

    def load(self, path):
        if not path.exists():
            return None
        state = read_json(path)
        if (not isinstance(state, dict) or state.get("version") != 1 or
                state.get("result") not in RESULTS | {"pending"} or
                type(state.get("retry_requested")) is not bool):
            raise ValueError("invalid runtime state; inspect before resetting")
        identifier(state.get("cycle"))
        identifier(state.get("native_id"))
        return state

    def mark(self, session, cycle, result):
        if not self.enabled():
            raise ValueError("project runtime is not enabled")
        if result not in RESULTS:
            raise ValueError("invalid maintenance result")
        path = self.path(session)
        with locked(path.with_suffix(".lock")):
            state = self.load(path)
            if not state or state["cycle"] != cycle:
                raise ValueError("stale or unknown cycle; marker rejected")
            state["result"] = result
            atomic_write(path, state)
        return {"result": result, "cycle": cycle}

    def instruction(self, session, state):
        args = [sys.executable, str(Path(__file__).resolve()), "mark", "--project",
                str(self.project), "--client", self.client, "--state-dir", str(self.base),
                "--records-dir", str(self.records),
                "--session", session, "--cycle", state["cycle"], "--result", "RESULT"]
        if os.name == "nt":
            command = "& " + " ".join("'" + arg.replace("'", "''") + "'" for arg in args)
        else:
            command = shlex.join(args)
        return ("Project root: " + str(self.project) + "; records directory: " + str(self.records) +
                ". Following the shared-work-state rules, check whether this turn produced anything "
                "worth handing off; update only the relevant records, and leave the documents alone "
                "if nothing changed. Then run the command below, replacing RESULT with updated / "
                "no_change / skipped / failed. Finish upkeep before writing the marker; if the user "
                "forbids all file writes, do not write the marker either. While waiting for the "
                "user's answer, do not continue unauthorized work.\n" + command)

    def reminder(self, session, state):
        return "[shared-work-state:" + state["cycle"] + "] Make the upkeep judgment once more, then stop.\n" + self.instruction(session, state)

    def hook(self, payload):
        if not isinstance(payload, dict):
            raise ValueError("hook input must be an object")
        event = payload.get("hook_event_name")
        if event not in EVENTS or payload.get("agent_id") or not self.enabled():
            return {}
        cwd = Path(identifier(payload.get("cwd"))).resolve(strict=True)
        if not cwd.is_relative_to(self.project):
            raise ValueError("hook cwd is outside the configured project")
        session = identifier(payload.get("session_id"))
        path = self.path(session)
        if event in {"SessionStart", "PostCompact"}:
            return context(event, "Shared work records are enabled for this project. Read " +
                           str(Path(__file__).resolve().parents[1] / "SKILL.md") +
                           "; project root: " + str(self.project) + "; records directory: " + str(self.records) +
                           ". When starting work or when context is missing, first read the project rules in the "
                           "root and INTENT in the records directory; consult the other records as the skill's "
                           "task rules require.")
        # Require native IDs: do not guess which turn an old marker belongs to.
        field = "turn_id" if self.client == "codex" else "prompt_id"
        native_id = identifier(payload.get(field))
        with locked(path.with_suffix(".lock")):
            state = self.load(path)
            if event == "UserPromptSubmit":
                # Codex may re-submit Stop's reason as a prompt with a new native ID.
                # Recognize only our exact persisted continuation, never user keywords.
                resumed = bool(state and state["retry_requested"] and
                               payload.get("prompt") == self.reminder(session, state))
                if resumed:
                    state["native_id"] = native_id
                elif not state or state["native_id"] != native_id:
                    state = {"version": 1, "cycle": uuid.uuid4().hex,
                             "native_id": native_id, "result": "pending", "retry_requested": False}
                atomic_write(path, state)
                return context(event, self.instruction(session, state))
            # Native continuation flag is a second guard, even if the cycle is missing.
            if event == "Stop" and payload.get("stop_hook_active") is True:
                if state and state["native_id"] == native_id:
                    state["retry_requested"] = True
                    atomic_write(path, state)
                return {} if state and state["native_id"] == native_id and state["result"] in DONE else warning("Continuation finished; upkeep not confirmed. No further continuation.")
            if not state or state["native_id"] != native_id:
                return warning("Turn ID missing or mismatched; turn allowed through. Upkeep not confirmed.")
            if event in {"Interrupt", "StopFailure"}:
                state["result"] = "skipped" if event == "Interrupt" else "failed"
                state["retry_requested"] = True
                atomic_write(path, state)
                return {}
            if state["result"] in DONE:
                return {}
            if state["retry_requested"]:
                return warning("A continuation was already requested this turn; upkeep not confirmed. Turn allowed through.")
            state["retry_requested"] = True
            atomic_write(path, state)  # Persist BEFORE requesting continuation.
            return {"decision": "block", "reason": self.reminder(session, state)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("hook", "mark", "status"):
        sub = commands.add_parser(name)
        sub.add_argument("--project", required=True)
        sub.add_argument("--records-dir", help="record directory relative to project; default: docs/work-state")
        sub.add_argument("--client", choices=("codex", "claude"), required=True)
        sub.add_argument("--state-dir", help="override runtime directory for isolated tests")
        if name != "hook":
            sub.add_argument("--session", required=True)
        if name == "mark":
            sub.add_argument("--cycle", required=True)
            sub.add_argument("--result", choices=sorted(RESULTS), required=True)
    args = parser.parse_args()
    try:
        runtime = Runtime(args.project, args.client, args.state_dir, args.records_dir)
        if args.command == "hook":
            output = runtime.hook(json.load(sys.stdin))
        elif args.command == "mark":
            output = runtime.mark(args.session, args.cycle, args.result)
        else:
            output = {"enabled": runtime.enabled(), "state": runtime.load(runtime.path(args.session))}
    except (OSError, ValueError, TypeError, KeyError) as exc:
        if args.command != "hook":
            print(str(exc), file=sys.stderr)
            return 1
        output = warning("Runtime fault; turn allowed through. Upkeep not confirmed: " + str(exc))
    print(json.dumps(output, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    raise SystemExit(main())
