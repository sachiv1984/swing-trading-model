#!/usr/bin/env python3
# Two hooks in one file:
#   SubagentStop - when a reviewer agent (.claude/agents/) finishes, write its review
#     record to claude/cycles/<active cycle>/reviews/. If its report has no usable
#     record block, send it back once with the reason.
#   PreToolUse (Edit|Write) - refuse a hand edit of a review record.
# scripts/check_independent_signoff.py then refuses a QA sign-off with no record, and
# scripts/workforce_scorecard.py counts them. A shell command can still write into the
# folder; the agent ID in each record lets it be traced to a transcript.
import json
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from agent_replay import RESULTS, agent_version  # noqa: E402
from review_records import FOLDER, REVIEWERS, parse  # noqa: E402

RECORD_PATH = re.compile(r"(?:^|/)(?:claude/cycles/[^/]+/reviews|tests/agent_replay/results)/[^/]+\.json$")


def read_transcript(path):
    """(report texts oldest first, usage summary) from a subagent transcript."""
    texts, tokens_in, tokens_out, model, times, seen = [], 0, 0, None, [], set()
    try:
        lines = Path(path).read_text(encoding="utf-8", errors="replace").splitlines()
    except (OSError, TypeError):
        return [], {}
    for line in lines:
        try:
            entry = json.loads(line)
        except ValueError:
            continue
        if not isinstance(entry, dict):
            continue
        if entry.get("timestamp"):
            times.append(entry["timestamp"])
        message = entry.get("message")
        if entry.get("type") != "assistant" or not isinstance(message, dict):
            continue
        model = message.get("model") or model
        # One API message is stored as several lines that repeat its usage.
        if message.get("id") not in seen or message.get("id") is None:
            seen.add(message.get("id"))
            usage = message.get("usage") or {}
            tokens_in += sum(usage.get(k) or 0 for k in
                             ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens"))
            tokens_out += usage.get("output_tokens") or 0
        for part in message.get("content") or []:
            if not isinstance(part, dict):
                continue
            if part.get("type") == "text":
                texts.append(part.get("text") or "")
            elif part.get("type") == "tool_use" and part.get("name") == "SubagentHandback":
                texts.append(str((part.get("input") or {}).get("message") or ""))
    summary = {"model": model, "tokens_in": tokens_in, "tokens_out": tokens_out}
    if times:
        def at(t):
            return datetime.fromisoformat(t.replace("Z", "+00:00"))
        summary |= {"started": times[0], "finished": times[-1],
                    "seconds": round((at(times[-1]) - at(times[0])).total_seconds())}
    return texts, summary


def commit_exists(sha, root=ROOT):
    return subprocess.run(["git", "cat-file", "-e", f"{sha}^{{commit}}"], cwd=root,
                          capture_output=True, timeout=10).returncode == 0


def handle_stop(data, root=ROOT, exists=commit_exists):
    """The hook's JSON answer, or None. Writes the record file."""
    agent = data.get("agent_type")
    if agent not in REVIEWERS:
        return None
    texts, usage = read_transcript(data.get("agent_transcript_path"))
    texts.append(data.get("last_assistant_message") or "")
    report = next((t for t in reversed(texts) if "```review-record" in t), "")
    record, problem = parse(report)
    if record and not exists(record["head_sha"]):
        record, problem = None, f"commit {record['head_sha']} does not exist here"
    if problem:
        if data.get("stop_hook_active"):
            return {"systemMessage": f"{agent} finished without a usable review record ({problem}). "
                                     "It does not count as a review: run it again."}
        return {"decision": "block", "reason": f"Your review was not recorded: {problem}. Send your full report "
                                               "again, ending with a correct ```review-record block."}
    if record["subject"].startswith("REPLAY-"):
        folder = root / RESULTS
    else:
        cycle = json.loads((root / ".claude_current_state.json").read_text())["active_cycle"]
        folder = root / FOLDER.format(cycle=cycle)
    folder.mkdir(parents=True, exist_ok=True)
    agent_id = re.sub(r"[^A-Za-z0-9-]", "", str(data.get("agent_id") or "unknown"))
    record = {"agent": agent, "agent_version": agent_version(agent, root), "agent_id": agent_id, "session_id": data.get("session_id"), **record, **usage}
    path = folder / f"{record['subject']}__{agent}__{agent_id}.json"
    path.write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return {"systemMessage": f"{agent} on {record['subject']}: {record['verdict']}, "
                             f"{len(record['findings'])} finding(s). Recorded in {path.relative_to(root)}"}


def main():
    try:
        data = json.load(sys.stdin)
    except ValueError:
        return 0
    if data.get("hook_event_name") == "PreToolUse":
        if RECORD_PATH.search(str((data.get("tool_input") or {}).get("file_path") or "")):
            print("BLOCKED - review records are written by a hook when a reviewer agent finishes. "
                  "Run the reviewer again instead of editing its record.", file=sys.stderr)
            return 2
        return 0
    answer = handle_stop(data)
    if answer:
        print(json.dumps(answer))
    return 0


if __name__ == "__main__":
    sys.exit(main())
