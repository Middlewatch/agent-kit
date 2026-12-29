#!/usr/bin/env python3
"""Tests for the standalone capture hooks.

Each test runs a hook's real entry point against a fake `autojournal`
binary and asserts on the payload it would have published. The last class
runs both against the installed binary in a scratch journal root and
is skipped when none is on PATH.

Run directly: `python3 test_adapters.py`. Standard library only, matching
the hooks themselves.
"""

import importlib.util
import json
import os
import pathlib
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
from io import StringIO

HERE = pathlib.Path(__file__).resolve().parent
REAL_BINARY = shutil.which("autojournal")


def load(name: str):
    spec = importlib.util.spec_from_file_location(f"aj_{name}", HERE / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


agy = load("antigravity")

FAKE_BINARY = """#!/usr/bin/env python3
import os, sys
out = os.environ["FAKE_AJ_OUT"]
calls = sum(1 for _ in open(out)) if os.path.exists(out) else 0
open(out, "a").write(sys.stdin.read().replace("\\n", " ") + "\\n")
exits = [int(x) for x in os.environ.get("FAKE_AJ_EXITS", "").split(",") if x]
sys.exit(exits[calls] if calls < len(exits) else 0)
"""


class HookHarness(unittest.TestCase):
    """A scratch dir, a fake binary that records every payload it is
    handed, and hook-related environment that cannot reach real memory."""

    def setUp(self):
        self.tmp = pathlib.Path(tempfile.mkdtemp())
        self.addCleanup(lambda: shutil.rmtree(self.tmp, ignore_errors=True))
        self.captured = self.tmp / "captured.jsonl"
        self.binary = self.tmp / "fake-autojournal"
        self.binary.write_text(FAKE_BINARY)
        self.binary.chmod(self.binary.stat().st_mode | stat.S_IEXEC)

        self._env = dict(os.environ)
        self.addCleanup(lambda: (os.environ.clear(), os.environ.update(self._env)))
        os.environ["AUTOJOURNAL_BIN"] = str(self.binary)
        os.environ["FAKE_AJ_OUT"] = str(self.captured)
        os.environ.pop("FAKE_AJ_EXITS", None)
        os.environ["AUTOJOURNAL_HOOK_ROOT"] = str(self.tmp / "journal")
        os.environ["AUTOJOURNAL_HOOK_INDEX"] = str(self.tmp / "index.json")
        os.environ["XDG_STATE_HOME"] = str(self.tmp / "state")

    def run_hook(self, module, payload):
        """Run one hook; return every payload published so far."""
        stdin, sys.stdin = sys.stdin, StringIO(json.dumps(payload))
        try:
            self.assertEqual(module.main(), 0)
        finally:
            sys.stdin = stdin
        if not self.captured.exists():
            return []
        return [json.loads(line) for line in self.captured.read_text().splitlines()]

    def write_jsonl(self, name, rows):
        path = self.tmp / name
        path.write_text("".join(json.dumps(r) + "\n" for r in rows))
        return str(path)


def agy_user(step, text, source="USER_EXPLICIT"):
    return {
        "step_index": step,
        "source": source,
        "type": "USER_INPUT",
        "status": "DONE",
        "created_at": "2026-11-10T22:54:31Z",
        "content": f"<USER_REQUEST>\n{text}\n</USER_REQUEST>\n<ADDITIONAL_METADATA>\n"
        "The current local time is: 2026-11-10T13:54:31-09:00.\n</ADDITIONAL_METADATA>",
    }


def agy_model(step, content=None, calls=None):
    row = {
        "step_index": step,
        "source": "MODEL",
        "type": "PLANNER_RESPONSE",
        "status": "DONE",
        "created_at": "2026-11-10T22:54:40Z",
    }
    if content is not None:
        row["content"] = content
    if calls is not None:
        row["tool_calls"] = calls
    return row


def agy_result(step):
    return {"step_index": step, "source": "MODEL", "type": "GENERIC", "status": "DONE", "content": "tool output"}


TOOL_TURN = [
    agy_user(0, "fix the greeting"),
    agy_model(1, "Reading the files first.", [
        {"name": "read_file", "args": {"Path": "/srv/repo/notes.md"}},
        {"name": "read_file", "args": {"Path": "/srv/repo/hello.py", "StartLine": 1}},
    ]),
    agy_result(2),
    agy_result(3),
    agy_model(4, None, [{"name": "edit_file", "args": {"Path": "/srv/repo/hello.py", "Target": "Helo", "Replacement": "Hello"}}]),
    agy_result(5),
    agy_model(6, None, [{"name": "run_command", "args": {"CommandLine": "python3 hello.py"}}]),
    agy_result(7),
    agy_model(8, "The script prints Hello, world."),
]


class AntigravityHook(HookHarness):
    def stop(self, rows, **extra):
        path = self.write_jsonl("transcript_full.jsonl", rows)
        payload = {"conversationId": "c0ffee00-1111", "transcriptPath": path, "cwd": "/srv/repo", **extra}
        return self.run_hook(agy, payload)

    def test_publishes_a_tool_turn(self):
        (got,) = self.stop(TOOL_TURN)
        self.assertEqual(got["harness"], "antigravity-cli")
        self.assertEqual(got["capture_policy"], "agy-stop.v1")
        self.assertEqual(got["session_id"], "c0ffee00-1111")
        self.assertEqual(got["turn_id"], "step-0")
        self.assertEqual(got["event_time_ms"], 1794351271000)
        self.assertEqual(got["user_content"], "fix the greeting")
        self.assertEqual(got["assistant_result"], "Reading the files first.\n\nThe script prints Hello, world.")
        self.assertEqual([t["name"] for t in got["tools"]], ["read_file", "edit_file", "run_command"])
        self.assertEqual(got["files"], [
            {"op": "read", "target": "/srv/repo/notes.md"},
            {"op": "read", "target": "/srv/repo/hello.py"},
        ])
        self.assertEqual(got["workspace_root"], "/srv/repo")
        self.assertNotIn("Replacement", json.dumps(got))

    def test_captures_only_the_last_turn(self):
        rows = TOOL_TURN + [agy_user(9, "what was misspelled?"), agy_model(11, "Helo")]
        (got,) = self.stop(rows)
        self.assertEqual(got["turn_id"], "step-9")
        self.assertEqual(got["assistant_result"], "Helo")
        self.assertEqual(got["tools"], [])
        self.assertNotIn("files", got)

    def test_skips_a_turn_stopped_mid_tool(self):
        self.assertEqual(self.stop(TOOL_TURN[:7]), [])

    def test_machine_input_never_starts_a_turn(self):
        rows = TOOL_TURN + [agy_user(9, "background task finished", source="SYSTEM"), agy_model(10, "Noted.")]
        (got,) = self.stop(rows)
        self.assertEqual(got["turn_id"], "step-0")
        self.assertTrue(got["assistant_result"].endswith("Noted."))

    def test_falls_back_to_workspace_paths(self):
        path = self.write_jsonl("transcript_full.jsonl", TOOL_TURN)
        (got,) = self.run_hook(agy, {"conversationId": "c1", "transcriptPath": path, "workspacePaths": ["/srv/other"]})
        self.assertEqual(got["workspace_root"], "/srv/other")

    def test_prefers_the_untruncated_transcript(self):
        self.write_jsonl("transcript_full.jsonl", [agy_user(0, "say it all"), agy_model(1, "the whole answer")])
        compact = self.write_jsonl("transcript.jsonl", [agy_user(0, "say it all"), agy_model(1, "the wh")])
        (got,) = self.run_hook(agy, {"conversationId": "c1", "transcriptPath": compact})
        self.assertEqual(got["assistant_result"], "the whole answer")

    def test_repeated_stop_sends_an_identical_payload(self):
        first = self.stop(TOOL_TURN)
        second = self.stop(TOOL_TURN)
        self.assertEqual(len(second), 2)
        self.assertEqual(first[0], second[1])

    def test_a_grown_turn_is_republished_under_a_second_id(self):
        os.environ["FAKE_AJ_EXITS"] = "3"
        got = self.stop(TOOL_TURN + [agy_model(10, "The background build passed too.")])
        self.assertEqual([p["turn_id"] for p in got], ["step-0", "step-0+10"])
        self.assertTrue(got[1]["assistant_result"].endswith("passed too."))

    def test_no_binary_is_a_silent_no_op(self):
        os.environ["AUTOJOURNAL_BIN"] = str(self.tmp / "does-not-exist")
        self.assertEqual(self.stop(TOOL_TURN), [])

    def test_stdout_is_always_one_json_object(self):
        for stdin in ("not json", json.dumps({"conversationId": "c1", "transcriptPath": "/nonexistent"})):
            done = subprocess.run([sys.executable, str(HERE / "antigravity.py")], input=stdin, capture_output=True, text=True)
            self.assertEqual(done.returncode, 0)
            self.assertEqual(json.loads(done.stdout), {"decision": "allow"})


@unittest.skipUnless(REAL_BINARY, "autojournal is not on PATH")
class InstalledBinary(HookHarness):
    """The payload is accepted by the installed engine, in a scratch root."""

    def setUp(self):
        super().setUp()
        os.environ["AUTOJOURNAL_BIN"] = REAL_BINARY

    def episodes(self):
        return sorted((self.tmp / "journal").rglob("aj1-*.md"))

    def field(self, path, key):
        return next(l.split(": ", 1)[1] for l in path.read_text().splitlines() if l.startswith(key + ": "))

    def test_antigravity_publish_duplicate_and_growth(self):
        payload = {"conversationId": "c0ffee00-1111", "cwd": "/srv/repo",
                   "transcriptPath": self.write_jsonl("transcript_full.jsonl", TOOL_TURN)}
        self.run_hook(agy, payload)
        self.run_hook(agy, payload)
        self.assertEqual(len(self.episodes()), 1)
        self.write_jsonl("transcript_full.jsonl", TOOL_TURN + [agy_model(10, "The background build passed too.")])
        self.run_hook(agy, payload)
        self.assertEqual(sorted(self.field(p, "turn_id") for p in self.episodes()), ["step-0", "step-0+10"])
        self.assertIn("- read /srv/repo/notes.md", self.episodes()[0].read_text())


if __name__ == "__main__":
    unittest.main()
