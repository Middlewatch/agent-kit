#!/usr/bin/env python3
"""Antigravity CLI 'Stop' hook: AutoJournal capture.

Publishes each completed `agy` turn through `autojournal capture` into the
owner-configured journal root. The binary owns identity, dedupe, atomic
publish, and index freshness; the hook only rebuilds the turn from the
transcript and ships one payload.

Wired as a Stop hook in ~/.gemini/config/plugins/autojournal/hooks.json. Reads
the hook payload on stdin ({conversationId, transcriptPath, cwd, workspacePaths,
...}) and always answers with one JSON object on stdout that lets the agent stop.
Non-blocking: any error means no capture, never a disrupted session.

Capture policy agy-stop.v1:
- The turn starts at the last USER_INPUT row the owner sent (source
  USER_EXPLICIT). Its prompt is the text inside <USER_REQUEST>; the
  harness blocks that follow it (<ADDITIONAL_METADATA>,
  <USER_SETTINGS_CHANGE>) are dropped.
- The body carries every nonempty PLANNER_RESPONSE text since the prompt,
  in order, joined by one blank line. Thinking, tool arguments, and tool
  results are never captured; tool names ride in the structured tools
  field, and read_file paths in the files field.
- A turn publishes only when its last PLANNER_RESPONSE is text without a
  tool call. A turn stopped mid-tool has no answer and is skipped.
- The prompt row's timestamp is the event time and its step index the turn
  id, so a repeated Stop for the same turn is a duplicate the binary
  absorbs.
- Stop can fire while background work is still running and fire again
  after the agent wakes and says more. The binary reports that longer
  redelivery as a conflict and keeps the first capture, so the hook
  publishes the grown turn once more under a turn id that also names its
  last response step. The corpus then holds both the early and the
  complete text.

Testing override: AUTOJOURNAL_HOOK_ROOT / AUTOJOURNAL_HOOK_INDEX pass
--root/--index to the binary instead of the owner config.
"""

import json
import os
import pathlib
import re
import shutil
import socket
import subprocess
import sys
import time
from datetime import datetime

HARNESS = "antigravity-cli"
ADAPTER_VERSION = "agy-stop-hook-1.0.0"
CAPTURE_POLICY = "agy-stop.v1"
EXIT_CONFLICT = 3
MAX_LIST = 256
USER_REQUEST = re.compile(r"<USER_REQUEST>\n?(.*?)\n?</USER_REQUEST>", re.S)
HARNESS_BLOCK = re.compile(
    r"<(ADDITIONAL_METADATA|USER_SETTINGS_CHANGE)>.*?</\1>", re.S
)


def resolve_binary() -> str | None:
    """AUTOJOURNAL_BIN, then the conventional user install, then PATH."""
    override = os.environ.get("AUTOJOURNAL_BIN", "").strip()
    if override:
        return override if os.access(override, os.X_OK) else None
    local = pathlib.Path.home() / ".local" / "bin" / "autojournal"
    if os.access(local, os.X_OK):
        return str(local)
    return shutil.which("autojournal")


def valid_token(value: object) -> bool:
    """The payload contract's token rule for names and identity fields."""
    return (
        isinstance(value, str)
        and 0 < len(value.encode("utf-8")) <= 128
        and all(ch.isascii() and (ch.isalnum() or ch in "._-:+/@") for ch in value)
    )


def valid_path(value: object) -> bool:
    """The payload contract's path rule. An invalid optional field would
    reject the whole capture, so such a value is omitted instead."""
    return (
        isinstance(value, str)
        and 0 < len(value.encode("utf-8")) <= 512
        and not any(ord(ch) < 0x20 or ord(ch) == 0x7F for ch in value)
    )


def origin_host() -> str | None:
    try:
        name = socket.gethostname().split(".")[0].strip()
    except Exception:
        return None
    return name if valid_token(name) else None


def home_relative(path: str) -> str:
    home = str(pathlib.Path.home())
    return "~" + path[len(home):] if path.startswith(home + os.sep) else path


def read_rows(transcript: str) -> list[dict] | None:
    """Every complete row of the untruncated transcript, in step order.
    The payload names either transcript file; the full one is preferred
    because the compact one cuts long fields."""
    path = pathlib.Path(transcript)
    full = path.with_name("transcript_full.jsonl")
    if path.name == "transcript.jsonl" and full.exists():
        path = full
    rows = []
    try:
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                try:
                    row = json.loads(line)
                except Exception:
                    continue
                if isinstance(row, dict) and isinstance(row.get("step_index"), int):
                    rows.append(row)
    except Exception:
        return None
    rows.sort(key=lambda r: r["step_index"])
    return rows


def prompt_text(content: object) -> str:
    if not isinstance(content, str):
        return ""
    match = USER_REQUEST.search(content)
    if match:
        return match.group(1).strip()
    return HARNESS_BLOCK.sub("", content).strip()


def project_turn(rows: list[dict]) -> dict | None:
    """The last owner turn as payload fields, or None when it has no
    prompt or did not end in an answer."""
    start = next(
        (
            i
            for i in range(len(rows) - 1, -1, -1)
            if rows[i].get("type") == "USER_INPUT"
            and rows[i].get("source", "USER_EXPLICIT") == "USER_EXPLICIT"
        ),
        None,
    )
    if start is None:
        return None
    prompt = prompt_text(rows[start].get("content"))
    if len(prompt) < 3:
        return None

    texts: list[str] = []
    tools: list[str] = []
    files: list[dict] = []
    last = None
    for row in rows[start + 1:]:
        if row.get("type") != "PLANNER_RESPONSE":
            continue
        last = row
        content = row.get("content")
        if isinstance(content, str) and content.strip():
            texts.append(content.strip())
        for call in row.get("tool_calls") or []:
            name = call.get("name") if isinstance(call, dict) else None
            if not valid_token(name):
                continue
            if name not in tools:
                tools.append(name)
            args = call.get("args")
            path = args.get("Path") if isinstance(args, dict) else None
            if name == "read_file" and isinstance(path, str):
                ref = {"op": "read", "target": home_relative(path)}
                if valid_path(ref["target"]) and ref["target"] == ref["target"].strip() and ref not in files:
                    files.append(ref)
    if last is None or last.get("tool_calls") or not texts:
        return None
    if not (isinstance(last.get("content"), str) and last["content"].strip()):
        return None

    event_time_ms = int(time.time() * 1000)
    try:
        stamp = rows[start]["created_at"]
        event_time_ms = int(datetime.fromisoformat(stamp.replace("Z", "+00:00")).timestamp() * 1000)
    except Exception:
        pass
    return {
        "turn_id": f"step-{rows[start]['step_index']}",
        "last_step": last["step_index"],
        "event_time_ms": event_time_ms,
        "user_content": prompt,
        "assistant_result": "\n\n".join(texts),
        "tools": [{"name": n} for n in tools[:MAX_LIST]],
        "files": files[:MAX_LIST],
    }


def publish(binary: str, capture: dict) -> int | None:
    cmd = [binary, "capture"]
    root = os.environ.get("AUTOJOURNAL_HOOK_ROOT")
    index = os.environ.get("AUTOJOURNAL_HOOK_INDEX")
    if root:
        cmd += ["--root", root]
    if index:
        cmd += ["--index", index]
    try:
        return subprocess.run(
            cmd,
            input=json.dumps(capture).encode(),
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=20,
        ).returncode
    except Exception:
        return None


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except Exception:
        return 0
    if not isinstance(payload, dict):
        return 0
    sid = payload.get("conversationId")
    transcript = payload.get("transcriptPath")
    if not valid_token(sid) or not isinstance(transcript, str) or not transcript:
        return 0
    binary = resolve_binary()
    if binary is None:
        return 0
    rows = read_rows(transcript)
    if not rows:
        return 0
    turn = project_turn(rows)
    if turn is None:
        return 0

    last_step = turn.pop("last_step")
    files = turn.pop("files")
    capture = {
        "schema_version": 1,
        "lane": "conversation",
        "harness": HARNESS,
        "adapter_version": ADAPTER_VERSION,
        "session_id": sid,
        "capture_policy": CAPTURE_POLICY,
        "turn_outcome": "completed",
        **turn,
    }
    if files:
        capture["files"] = files
    paths = payload.get("workspacePaths")
    cwd = payload.get("cwd") or (paths[0] if isinstance(paths, list) and paths else None)
    if valid_path(cwd):
        capture["workspace_root"] = cwd
    host = origin_host()
    if host is not None:
        capture["host"] = host

    if publish(binary, capture) == EXIT_CONFLICT:
        # The turn grew after an earlier Stop already captured it.
        capture["turn_id"] = f"{capture['turn_id']}+{last_step}"
        publish(binary, capture)
    return 0


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass
    # The Stop contract wants a JSON object; any decision but "continue"
    # lets the agent stop.
    print(json.dumps({"decision": "allow"}))
    sys.exit(0)
