"""Isolated behavioral tests: no installed hooks, network, or business-file writes."""
import concurrent.futures
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "runtime.py"
spec = importlib.util.spec_from_file_location("shared_runtime", SCRIPT)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class RuntimeTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="shared-state-test-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / "项目 with spaces"
        self.root.mkdir()
        (self.root / ".shared-work-state").mkdir()
        self.config = self.root / ".shared-work-state" / "config.json"
        self.config.write_text('{"enabled": true}', encoding="utf-8")
        self.runtime = module.Runtime(self.root, "codex")
        self.records = self.root / "docs" / "work-state"
        self.records.mkdir(parents=True)
        self.business = self.records / "STATE.md"
        self.business.write_text("work result, must stay unchanged", encoding="utf-8")

    def event(self, name, turn="t1", session="s1", **extra):
        return dict(hook_event_name=name, session_id=session, turn_id=turn,
                    cwd=str(self.root), **extra)

    def begin(self, turn="t1", session="s1"):
        self.runtime.hook(self.event("UserPromptSubmit", turn, session, prompt="user content must not be written to disk"))
        return self.runtime.load(self.runtime.path(session))

    def cli(self, command, payload=None, *extra):
        return subprocess.run([sys.executable, "-B", str(SCRIPT), command,
                               "--project", str(self.root), "--client", "codex", *extra],
                              input=json.dumps(payload, ensure_ascii=False) if payload is not None else None,
                              text=True, encoding="utf-8", capture_output=True, timeout=5)

    def test_disabled_has_no_side_effects(self):
        for config in (None, '{"enabled": false}'):
            if config is None:
                self.config.unlink()
            else:
                self.config.write_text(config, encoding="utf-8")
            self.assertEqual({}, self.runtime.hook(self.event("UserPromptSubmit")))
            self.assertFalse(self.runtime.base.exists())

    def test_valid_results_release_without_touching_documents(self):
        for result in module.DONE:
            state = self.begin(result)
            self.runtime.mark("s1", state["cycle"], result)
            self.assertEqual({}, self.runtime.hook(self.event("Stop", result)))
        self.assertEqual("work result, must stay unchanged", self.business.read_text(encoding="utf-8"))

    def test_missing_marker_retries_only_once_even_without_active_flag(self):
        self.begin()
        first = self.runtime.hook(self.event("Stop"))
        self.assertEqual("block", first["decision"])
        second = module.Runtime(self.root, "codex").hook(self.event("Stop"))
        self.assertNotIn("decision", second)
        self.assertIn("systemMessage", second)

    def test_native_continuation_guard(self):
        self.begin()
        self.assertNotIn("decision", self.runtime.hook(self.event("Stop", stop_hook_active=True)))
        self.assertNotIn("decision", self.runtime.hook(self.event("Stop")))

    def test_continuation_prompt_does_not_reset_retry(self):
        before = self.begin()
        reason = self.runtime.hook(self.event("Stop"))["reason"]
        self.runtime.hook(self.event("UserPromptSubmit", "continuation", prompt=reason))
        after = self.runtime.load(self.runtime.path("s1"))
        self.assertEqual(before["cycle"], after["cycle"])
        self.assertTrue(after["retry_requested"])
        self.assertNotIn("decision", self.runtime.hook(self.event("Stop", "continuation")))
        self.runtime.mark("s1", after["cycle"], "no_change")
        self.assertEqual({}, self.runtime.hook(self.event("Stop", "continuation")))

    def test_new_real_input_after_retry_gets_fresh_cycle(self):
        first = self.begin()
        self.runtime.hook(self.event("Stop"))
        second = self.begin("t2")
        self.assertNotEqual(first["cycle"], second["cycle"])
        self.assertFalse(second["retry_requested"])
        self.assertEqual("block", self.runtime.hook(self.event("Stop", "t2"))["decision"])

    def test_old_marker_and_late_stop_cannot_finish_new_turn(self):
        first = self.begin()
        second = self.begin("t2")
        with self.assertRaises(ValueError):
            self.runtime.mark("s1", first["cycle"], "updated")
        self.assertNotIn("decision", self.runtime.hook(self.event("Stop", "t1")))
        self.assertEqual("pending", self.runtime.load(self.runtime.path("s1"))["result"])
        self.assertEqual("block", self.runtime.hook(self.event("Stop", "t2"))["decision"])

    def test_duplicate_start_and_resume_preserve_marker(self):
        first = self.begin()
        self.runtime.mark("s1", first["cycle"], "updated")
        self.begin()
        for event in ("SessionStart", "PostCompact"):
            self.runtime.hook(self.event(event))
        self.assertEqual({}, self.runtime.hook(self.event("Stop")))

    def test_failed_maintenance_is_not_success(self):
        state = self.begin()
        self.runtime.mark("s1", state["cycle"], "failed")
        self.assertEqual("block", self.runtime.hook(self.event("Stop"))["decision"])
        self.assertIn("systemMessage", self.runtime.hook(self.event("Stop")))

    def test_claude_uses_prompt_id(self):
        runtime = module.Runtime(self.root, "claude")
        payload = dict(hook_event_name="UserPromptSubmit", session_id="s1",
                       prompt_id="p1", cwd=str(self.root), prompt="hello")
        runtime.hook(payload)
        payload["hook_event_name"] = "Stop"
        self.assertEqual("block", runtime.hook(payload)["decision"])
        payload["stop_hook_active"] = True
        self.assertNotIn("decision", runtime.hook(payload))

    def test_missing_ids_fail_open_at_cli(self):
        payload = self.event("UserPromptSubmit")
        del payload["turn_id"]
        run = self.cli("hook", payload)
        self.assertEqual(0, run.returncode)
        self.assertIn("systemMessage", json.loads(run.stdout))
        self.assertFalse(self.runtime.base.exists())

    def test_isolation_for_sessions_clients_and_projects(self):
        a, b = self.begin(session="s1"), self.begin(session="s2")
        self.runtime.mark("s1", a["cycle"], "updated")
        self.assertEqual("pending", self.runtime.load(self.runtime.path("s2"))["result"])
        claude = module.Runtime(self.root, "claude")
        self.assertNotEqual(claude.path("s1"), self.runtime.path("s1"))
        other = Path(self.temp.name) / "other"
        other.mkdir()
        self.assertNotEqual(module.Runtime(other, "codex", self.runtime.base).path("s1"),
                            self.runtime.path("s1"))
        with self.assertRaises(ValueError):
            self.runtime.mark("s2", a["cycle"], "updated")

    def test_parallel_stop_only_one_requests_retry(self):
        self.begin()
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
            results = list(pool.map(lambda _: self.runtime.hook(self.event("Stop")), range(4)))
        self.assertEqual(1, sum(result.get("decision") == "block" for result in results))

    def test_interruption_does_not_restart(self):
        self.begin()
        self.assertEqual({}, self.runtime.hook(self.event("Interrupt")))
        self.assertEqual({}, self.runtime.hook(self.event("Stop")))
        self.begin("t2")
        self.assertEqual("block", self.runtime.hook(self.event("Stop", "t2"))["decision"])

    def test_corrupt_state_and_bad_json_fail_open(self):
        self.begin()
        self.runtime.path("s1").write_text("{bad json", encoding="utf-8")
        run = self.cli("hook", self.event("Stop"))
        self.assertEqual(0, run.returncode)
        self.assertNotIn("decision", json.loads(run.stdout))
        self.assertIn("systemMessage", json.loads(run.stdout))
        run = subprocess.run([sys.executable, "-B", str(SCRIPT), "hook", "--project", str(self.root),
                              "--client", "codex"], input="not-json", text=True,
                             encoding="utf-8", capture_output=True, timeout=5)
        self.assertEqual(0, run.returncode)
        self.assertIn("systemMessage", json.loads(run.stdout))

    def test_busy_lock_fails_open_without_deleting_lock(self):
        self.begin()
        lock = self.runtime.path("s1").with_suffix(".lock")
        lock.write_text("busy", encoding="utf-8")
        run = self.cli("hook", self.event("Stop"))
        self.assertEqual(0, run.returncode)
        self.assertIn("systemMessage", json.loads(run.stdout))
        self.assertTrue(lock.exists())

    def test_failed_atomic_write_preserves_previous_state(self):
        self.begin()
        path = self.runtime.path("s1")
        previous = path.read_bytes()
        with patch.object(module.os, "replace", side_effect=OSError("disk failure")):
            with self.assertRaises(OSError):
                self.runtime.hook(self.event("Stop"))
        self.assertEqual(previous, path.read_bytes())
        self.assertFalse(list(path.parent.glob(".write-*")))
        self.assertFalse(path.with_suffix(".lock").exists())

    def test_cli_roundtrip_and_marker_error(self):
        run = self.cli("hook", self.event("UserPromptSubmit", prompt="hello"))
        self.assertIn("mark", json.loads(run.stdout)["hookSpecificOutput"]["additionalContext"])
        state = self.runtime.load(self.runtime.path("s1"))
        run = self.cli("mark", None, "--session", "s1", "--cycle", state["cycle"], "--result", "updated")
        self.assertEqual(0, run.returncode, run.stderr)
        self.assertEqual({}, json.loads(self.cli("hook", self.event("Stop")).stdout))
        run = self.cli("mark", None, "--session", "s1", "--cycle", "old", "--result", "updated")
        self.assertEqual(1, run.returncode)

    def test_unknown_events_subagents_and_wrong_project(self):
        self.assertEqual({}, self.runtime.hook(self.event("PreToolUse")))
        self.assertEqual({}, self.runtime.hook(self.event("UserPromptSubmit", agent_id="child")))
        payload = self.event("UserPromptSubmit")
        payload["cwd"] = self.temp.name
        run = self.cli("hook", payload)
        self.assertIn("systemMessage", json.loads(run.stdout))
        self.assertFalse(self.runtime.base.exists())

    def test_prompt_text_not_stored(self):
        self.begin()
        self.assertNotIn("user content", self.runtime.path("s1").read_text(encoding="utf-8"))

    def test_nested_cwd_uses_project_records_and_root_runtime(self):
        nested = self.root / "src" / "feature"
        nested.mkdir(parents=True)
        start = self.event("SessionStart")
        start["cwd"] = str(nested)
        message = self.runtime.hook(start)["hookSpecificOutput"]["additionalContext"]
        self.assertIn(str(self.records.resolve()), message)
        submit = self.event("UserPromptSubmit", prompt="test")
        submit["cwd"] = str(nested)
        message = self.runtime.hook(submit)["hookSpecificOutput"]["additionalContext"]
        self.assertIn(str(self.records.resolve()), message)
        self.assertIn("--records-dir", message)
        self.assertTrue(self.runtime.path("s1").is_file())
        self.assertFalse((nested / ".shared-work-state").exists())
        self.assertFalse((self.records / ".shared-work-state").exists())
        self.assertFalse((self.root / "STATE.md").exists())

    def test_custom_relative_records_are_relative_to_project(self):
        runtime = module.Runtime(self.root, "codex", records_dir="docs/alternate")
        self.assertEqual((self.root / "docs/alternate").resolve(), runtime.records)
        runtime.hook(self.event("UserPromptSubmit", prompt="test"))
        state = runtime.load(runtime.path("s1"))
        instruction = runtime.instruction("s1", state)
        self.assertIn(str(runtime.records), instruction)
        result = self.cli("mark", None, "--records-dir", "docs/alternate", "--session", "s1",
                          "--cycle", state["cycle"], "--result", "no_change")
        self.assertEqual(0, result.returncode, result.stderr)

    def test_outside_records_are_rejected(self):
        with self.assertRaises(ValueError):
            module.Runtime(self.root, "codex", records_dir="../outside")
        with self.assertRaises(ValueError):
            module.Runtime(self.root, "codex", records_dir=self.temp.name)

    def test_cli_startup_and_continuation_use_new_records_location(self):
        for client, field in (("codex", "turn_id"), ("claude", "prompt_id")):
            runtime = module.Runtime(self.root, client)
            payload = dict(hook_event_name="UserPromptSubmit", session_id="new-path-session",
                           cwd=str(self.records), prompt="sample", **{field: "path-turn"})
            runtime.hook(payload)
            payload["hook_event_name"] = "Stop"
            reason = runtime.hook(payload)["reason"]
            self.assertIn(str(self.records.resolve()), reason)
            self.assertIn("--records-dir", reason)
            payload.update(hook_event_name="UserPromptSubmit", prompt=reason)
            payload[field] = "continued-path-turn"
            runtime.hook(payload)
            payload["hook_event_name"] = "Stop"
            self.assertNotIn("decision", runtime.hook(payload))


if __name__ == "__main__":
    unittest.main()
