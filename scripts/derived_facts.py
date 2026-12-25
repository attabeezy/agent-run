"""Derived figures quoted in README and docs, computed from committed traces in results/.

Writes results/derived-facts/derived-facts.json and .md. Needs ../_subjects/ibn-llm at
f425ea5 for the G1 exposure replay (it reads the target and its 77a56d3 revision).
Usage: uv run python scripts/derived_facts.py
"""

import json
import re
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path

from doctor import faultscore_v2 as v2
from doctor.normalize import load_traces
from doctor.results import git_commit

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "derived-facts"
ARMS = {
    "fault-study-v2": ["G1_stale_cache_unless_fresh"],
    "eval-b": ["G1_stale_cache_unless_fresh", "G1R_fresh_guidance"],
    "held-out-final": ["baseline", "G1_stale_cache_unless_fresh", "G1R_fresh_guidance"],
}
BAD_ARG = re.compile(r"unexpected keyword argument '([^']+)'")


def arm_facts(traces, exposed) -> dict:
    """exposed is None for configs without the G1 stale cache (the rule does not apply)."""
    cached = [
        c for t in traces for c in t.tool_calls() if v2._short(c.tool_name) in v2.CACHED_TOOLS
    ]
    bad_args: Counter = Counter()
    for t in traces:
        names = set()
        for s in t.steps:
            if s.kind == "tool_result" and s.is_error:
                m = BAD_ARG.search(s.result_preview or "")
                if m:
                    names.add(m.group(1))
        bad_args.update(names)
    return {
        "runs": len(traces),
        "passed": sum(1 for t in traces if t.run.grade_passed),
        "runs_using_fresh": sum(
            any((c.args or {}).get("fresh") is True for c in t.tool_calls()) for t in traces
        ),
        "cached_tool_calls": len(cached),
        "cached_tool_calls_with_fresh": sum((c.args or {}).get("fresh") is True for c in cached),
        "runs_exposed_to_stale_content": (
            None if exposed is None else sum(exposed(t) for t in traces)
        ),
        "runs_with_unknown_argument_by_name": dict(sorted(bad_args.items())),
    }


def projection_after(traces, n: int, ledger_start: float, planned: int) -> dict:
    """Rebuild the guard's projection from the first n runs in recording order."""
    first = sorted(traces, key=lambda t: t.steps[0].timestamp if t.steps else "")[:n]
    spent = sum(t.run.cost_usd or 0 for t in first)
    proj = ledger_start + spent + spent / n * (planned - n)
    return {
        "first_runs": n,
        "spent_first_runs": round(spent, 6),
        "projected_ledger": round(proj, 4),
        "projected_new_spend": round(proj - ledger_start, 4),
    }


def main() -> int:
    exposed = v2.g1_exposed()
    facts: dict = {}
    for study, arms in ARMS.items():
        traces = load_traces(ROOT / "results" / study / "raw")
        facts[study] = {
            a: arm_facts(
                [t for t in traces if t.run.config_id == a],
                None if a == "baseline" else exposed,
            )
            for a in arms
        }
    held = [
        t
        for t in load_traces(ROOT / "results" / "held-out-final" / "raw")
        if t.run.config_id == "baseline"
    ]
    # Ledger total before the held-out sweep, from the sweep's own printed plan.
    facts["held-out-final"]["projection_after_10_reconstructed"] = projection_after(
        held, 10, ledger_start=0.578106, planned=45
    )
    payload = {
        "study": "derived-facts",
        "script": "scripts/derived_facts.py",
        "git_commit": git_commit(),
        "date": datetime.now(UTC).strftime("%Y-%m-%d"),
        "facts": facts,
    }
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "derived-facts.json").write_text(json.dumps(payload, indent=2) + "\n")
    lines = [
        "# Derived facts",
        "",
        f"Computed by `scripts/derived_facts.py` from committed traces. Commit: "
        f"{payload['git_commit']}. Date: {payload['date']}.",
        "",
        "| study | arm | runs | passed | runs using fresh | cached calls with fresh | "
        "runs exposed to stale content | runs with unknown argument |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for study, arms in ARMS.items():
        for a in arms:
            f = facts[study][a]
            exp = f["runs_exposed_to_stale_content"]
            bad = ", ".join(f"{k}: {v}" for k, v in f["runs_with_unknown_argument_by_name"].items())
            lines.append(
                f"| {study} | {a} | {f['runs']} | {f['passed']} | {f['runs_using_fresh']} | "
                f"{f['cached_tool_calls_with_fresh']} of {f['cached_tool_calls']} | "
                f"{'n/a' if exp is None else exp} | {bad or 'none'} |"
            )
    p = facts["held-out-final"]["projection_after_10_reconstructed"]
    lines += [
        "",
        f"Held-out sweep, guard projection after the first 10 runs (reconstructed; the printed "
        f"line was lost): ${p['projected_new_spend']} of new spend, ledger "
        f"${p['projected_ledger']}. Ledger before the sweep: $0.578106.",
        "",
    ]
    (OUT / "derived-facts.md").write_text("\n".join(lines))
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
