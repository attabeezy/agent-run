"""Re-grade recorded runs with the current graders and list verdicts that change.

Read-only: traces are not modified. Usage: uv run python scripts/regrade_check.py results/*/raw
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from evals.graders import grade  # noqa: E402

TASKS = {
    t["id"]: t for t in map(json.loads, (ROOT / "evals" / "tasks.jsonl").read_text().splitlines())
}


def main(dirs: list[str]) -> int:
    total = changed = 0
    for d in dirs:
        for f in sorted(Path(d).glob("*.jsonl")):
            lines = [json.loads(x) for x in f.read_text().splitlines()]
            res = next((x for x in lines if x["type"] == "result"), None)
            old = next((x for x in lines if x["type"] == "grade"), None)
            if res is None or old is None or old["task_id"] not in TASKS:
                continue
            total += 1
            new, detail = grade(TASKS[old["task_id"]], res.get("result") or "")
            if new != old["passed"]:
                changed += 1
                print(f"{f.name}: recorded {old['passed']} -> now {new}: {detail}")
    print(f"regraded {total} runs; verdicts changed: {changed}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
