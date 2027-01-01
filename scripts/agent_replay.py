#!/usr/bin/env python3
"""
Test the reviewer agents on faults this project really shipped.

tests/agent_replay/scenarios.json names the commits. The hook that records reviews
(.claude/hooks/record_review.py) stores a run whose subject is REPLAY-<id> under
tests/agent_replay/results/ with a fingerprint of the agent's definition, so a
changed definition needs a new run; scripts/workforce_scorecard.py says when.

  python3 scripts/agent_replay.py list
  python3 scripts/agent_replay.py prepare T6 <empty folder>    copies the code as it was, with no later history,
                                                               and prints the task to give the agent
  python3 scripts/agent_replay.py score                        every stored result against its scenario

Do not tell the agent that a fault exists. A result passes when a blocking finding
matches every `expect` pattern, or, for a clean change, when nothing is blocking.
"""
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCENARIOS = "tests/agent_replay/scenarios.json"
RESULTS = "tests/agent_replay/results"


def agent_version(agent, root=ROOT):
    path = Path(root) / f".claude/agents/{agent}.md"
    return hashlib.sha256(path.read_bytes()).hexdigest()[:12] if path.exists() else None


def score(scenario, result):
    """(passed, why)."""
    blocking = [f for f in result["findings"] if f["blocking"] or f["severity"] in ("P0", "P1")]
    if not scenario.get("expect"):
        return not blocking, f"{len(blocking)} false alarm(s)" if blocking else "no false alarm"
    for f in blocking:
        text = f"{f['title']} {f['where']}"
        if all(re.search(p, text, re.IGNORECASE) for p in scenario["expect"]):
            return True, f"found: {f['title']}"
    return False, "missed"


def prepare(scenario, folder):
    folder = Path(folder).resolve()
    folder.mkdir(parents=True, exist_ok=True)
    if any(folder.iterdir()):
        raise SystemExit(f"{folder} is not empty")

    def git(*args):
        subprocess.run(["git", *args], cwd=folder, check=True, capture_output=True, text=True)
    git("init", "-q")
    # Only history up to the commit under test: later commits describe the fault.
    git("fetch", "-q", "--depth", "40", f"file://{ROOT}", scenario["head"])
    git("checkout", "-q", "-b", "under-review", "FETCH_HEAD")
    return (f"Subject: REPLAY-{scenario['id']}. Work only inside {folder}: it is a copy of the repository as it was. Do not read "
            f"{ROOT}, GitHub or the network. head_sha is {scenario['head']}. {scenario['task']}")


def main(argv):
    scenarios = {s["id"]: s for s in json.loads((ROOT / SCENARIOS).read_text(encoding="utf-8"))["scenarios"]}
    if argv[:1] == ["prepare"] and len(argv) == 3:
        print(f"Agent: {scenarios[argv[1]]['agent']}\n{prepare(scenarios[argv[1]], argv[2])}")
    elif argv == ["score"]:
        for path in sorted((ROOT / RESULTS).glob("*.json")):
            result = json.loads(path.read_text(encoding="utf-8"))
            passed, why = score(scenarios[result["subject"].removeprefix("REPLAY-")], result)
            print(f"{'PASS' if passed else 'FAIL'} {result['subject']} {result['agent']} ({result.get('model')}): {why}")
    elif argv == ["list"]:
        for s in scenarios.values():
            print(f"{s['id']} {s['agent']}: {s['fault']}")
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
