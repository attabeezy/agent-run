"""Score the detectors against planted faults (Eval A): precision, recall, false alarms.

Inputs: one run directory per fault (named by fault id), a directory of clean runs, and the
labels in evals/faults/*.json, which were written before any run and are not edited here.

Definitions (run level, strict = primary labels only):
- A faulty run is detected if any detector in its fault's `expected_detectors` fires on it.
- Recall per fault = detected runs / runs. Fault-level detection = detected in >= 1 run.
- Precision = findings whose detector is in the run's expected set / all findings on faulty
  and clean runs. Lenient precision also counts the fault's `also_possible` detectors.
  Every finding on a clean run is a false alarm.
- False alarms per clean run = findings on clean runs / clean runs.
"""

from __future__ import annotations

import json
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from doctor.detectors import DETECTORS, run_detectors
from doctor.normalize import Trace, load_traces, read_jsonl

# Per-run label rules, copied from evals/faults/README.md ("Known limits before running")
# and each fault's rationale, written before any run. A run that does not meet its fault's
# rule is not labelled faulty under rule-level scoring. Faults without a rule: every run.
LABEL_RULES = {
    "F2_unpaginated_results": (
        "a tool result above 20,000 characters",
        lambda t: any(s.kind == "tool_result" and s.result_chars > 20_000 for s in t.steps),
    ),
    "F3_unhelpful_errors": (
        "at least one tool error",
        lambda t: any(s.kind == "tool_result" and s.is_error for s in t.steps),
    ),
    "F7_no_verification": ("the run is graded", lambda t: t.run.grade_passed is not None),
}


# Post-hoc diagnostic, NOT a label: did the planted condition show up in the agent's tool
# output at all? Written after the fault study to explain misses; labels are unchanged.
def _result_has(text: str):
    """Search the stored tool-result content (first 4,000 chars), not the short preview."""

    def check(t: Trace) -> bool:
        if not t.path:
            return any(s.kind == "tool_result" and text in s.result_preview for s in t.steps)
        return any(
            x["type"] == "tool_result" and text in (x.get("content") or "")
            for x in read_jsonl(t.path)
        )

    return check


EXPOSURE = {
    "F2_unpaginated_results": LABEL_RULES["F2_unpaginated_results"][1],
    "F3_unhelpful_errors": _result_has("Error."),
    "F5_undocumented_argument_format": _result_has("Input validation error"),
    "F6_stale_result_hint": _result_has("results can be stale"),
    "F8_pagination_without_cursor": _result_has("call again to see more"),
}

BY_CONSTRUCTION = {
    "F2_unpaginated_results": "the F2 label rule (result > 20,000 chars) equals the D3 "
    "threshold, so rule-level F2 recall on D3 is true by construction",
    "F5_undocumented_argument_format": "the planted F5 error text starts with 'Input "
    "validation error', which D5_PATTERN matches, so F5 recall on D5 is largely by construction",
}


def rule_eligible(fid: str, trace: Trace, rules: dict | None = None) -> bool:
    rule = (LABEL_RULES if rules is None else rules).get(fid)
    return True if rule is None else bool(rule[1](trace))


def _rate(p: int, n: int) -> str:
    return f"{p} of {n} ({100 * p / n:.0f}%)" if n else "n/a"


def score(
    fault_dirs: dict[str, Path],
    clean_dir: Path | list[Path],
    labels: dict[str, dict[str, Any]],
    rules: dict | None = None,
    exposure: dict | None = None,
    by_construction: dict | None = None,
) -> dict[str, Any]:
    rules = LABEL_RULES if rules is None else rules
    exposure = EXPOSURE if exposure is None else exposure
    by_construction = BY_CONSTRUCTION if by_construction is None else by_construction
    clean_dirs = clean_dir if isinstance(clean_dir, list) else [clean_dir]
    per_fault = []
    tp = tp_lenient = total_findings = 0
    for fid, d in sorted(fault_dirs.items()):
        lab = labels[fid]
        expected = set(lab["expected_detectors"])
        lenient = expected | set(lab.get("also_possible", []))
        traces = load_traces(d)
        detected = 0
        eligible = eligible_detected = exposed = 0
        fired = Counter()
        for t in traces:
            found = run_detectors(t)
            names = {f.detector for f in found}
            fired.update(names)
            detected += bool(names & expected)
            if fid in exposure and exposure[fid](t):
                exposed += 1
            if rule_eligible(fid, t, rules):
                eligible += 1
                eligible_detected += bool(names & expected)
            total_findings += len(found)
            tp += sum(1 for f in found if f.detector in expected)
            tp_lenient += sum(1 for f in found if f.detector in lenient)
        per_fault.append(
            {
                "fault": fid,
                "expected": sorted(expected),
                "also_possible": sorted(lenient - expected),
                "expected_implemented": sorted(expected & set(DETECTORS)),
                "runs": len(traces),
                "detected_runs": detected,
                "recall": _rate(detected, len(traces)),
                "fault_detected": detected > 0,
                "label_rule": rules[fid][0] if fid in rules else "every run",
                "rule_runs": eligible,
                "rule_detected_runs": eligible_detected,
                "rule_recall": _rate(eligible_detected, eligible),
                "by_construction": by_construction.get(fid),
                "exposed_runs": exposed if fid in exposure else None,
                "runs_with_detector": dict(sorted(fired.items())),
                "passes": sum(1 for t in traces if t.run.grade_passed),
                "cost_usd": round(sum(t.run.cost_usd or 0 for t in traces), 6),
            }
        )
    clean = [t for d in clean_dirs for t in load_traces(d)]
    clean_found = [f for t in clean for f in run_detectors(t)]
    total_findings += len(clean_found)
    runs = sum(r["runs"] for r in per_fault)
    detected = sum(r["detected_runs"] for r in per_fault)
    return {
        "per_fault": per_fault,
        "clean": {
            "runs": len(clean),
            "findings": len(clean_found),
            "by_detector": dict(sorted(Counter(f.detector for f in clean_found).items())),
            "false_alarms_per_clean_run": round(len(clean_found) / len(clean), 3)
            if clean
            else None,
            "runs_with_any_finding": sum(1 for t in clean if run_detectors(t)),
        },
        "summary": {
            "faulty_runs": runs,
            "detected_runs": detected,
            "recall_runs": _rate(detected, runs),
            "recall_rule_level": _rate(
                sum(r["rule_detected_runs"] for r in per_fault),
                sum(r["rule_runs"] for r in per_fault),
            ),
            "faults_detected": f"{sum(r['fault_detected'] for r in per_fault)} of {len(per_fault)}",
            "findings_total": total_findings,
            "true_positive_findings": tp,
            "precision": _rate(tp, total_findings),
            "precision_lenient": _rate(tp_lenient, total_findings),
        },
    }


def render(payload: dict[str, Any]) -> str:
    s, c = payload["summary"], payload["clean"]
    out = [
        f"# {payload.get('title', 'Fault study: detector precision and recall')}",
        "",
        f"Model: {', '.join(payload['models'])}. Date: {payload['date']}. Commit: "
        f"{payload['git_commit']}. Labels written {payload.get('labelled_on', '2026-12-23')} "
        "before any run. Run-level, strict "
        "(primary labels); lenient precision also accepts each fault's also_possible labels.",
        "",
        f"- Recall, run level (every run of a fault counts as faulty): {s['recall_runs']}.",
        f"- Recall, rule level (only runs meeting the documented per-run label rule): "
        f"{s['recall_rule_level']}.",
        f"- Faults detected in at least one run: {s['faults_detected']}.",
        f"- Precision: {s['precision']} of findings (lenient {s['precision_lenient']}).",
        f"- Clean runs: {c['runs']}, findings {c['findings']} "
        f"({c['false_alarms_per_clean_run']} per clean run), by detector {c['by_detector']}.",
        "",
        "| fault | expected | runs | run-level recall | label rule | rule-level recall | "
        "exposed runs (post-hoc) | runs per detector fired | pass | cost |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for r in payload["rows"]:
        exp = ", ".join(r["expected"])
        if not r["expected_implemented"]:
            exp += " (not implemented)"
        fired = ", ".join(f"{k}:{v}" for k, v in r["runs_with_detector"].items()) or "none"
        out.append(
            f"| {r['fault']} | {exp} | {r['runs']} | {r['recall']} | {r['label_rule']} | "
            f"{r['rule_recall']} | "
            f"{'-' if r['exposed_runs'] is None else r['exposed_runs']} | {fired} | "
            f"{r['passes']} of {r['runs']} | "
            f"${r['cost_usd']:.6f} |"
        )
    notes = [
        f"- {r['fault']}: {r['by_construction']}."
        for r in payload["rows"]
        if r.get("by_construction")
    ]
    if payload.get("study") == "fault-study-v2":
        out += [
            "",
            "v2 was designed after seeing v1 (evals/faults_v2/README.md). Each fault's label "
            "rule decides from the trace whether the fault was present; rule-level recall "
            "counts only those runs. For v2 the exposed-runs column equals the label rule.",
            "",
            "Misses and false alarms are listed as measured.",
            "",
        ]
        return "\n".join(out)
    out += [
        "",
        "Partly true by construction (labels and planted faults were fixed before any run "
        "and are not changed):",
        *notes,
        "",
        "The more meaningful evidence is the false-alarm rate on clean runs, recall on the "
        "other faults, and the unplanted real failure in the target repo (the ibn-llm "
        "FlowConflict-ODL.csv hash mismatch behind task t14).",
        "",
        "Exposed runs (post-hoc diagnostic, added after the runs, not a label): runs whose "
        "tool output shows the planted condition (F2 result > 20,000 chars, F3 'Error.', F5 "
        "validation error, F6 stale note, F8 'call again'). A fault that was exposed but "
        "did not change the agent's behaviour leaves nothing for a run-evidence detector "
        "to find.",
        "",
        "Misses and false alarms are listed as measured.",
        "",
    ]
    return "\n".join(out)


def write_scores(
    faults_root: Path,
    clean_dir: Path | list[Path],
    labels_dir: Path,
    out_dir: Path,
    git_commit: str = "unknown",
    name: str = "fault-study",
    note: str = "",
) -> dict[str, Any]:
    labels = {p.stem: json.loads(p.read_text()) for p in labels_dir.glob("*.json")}
    fault_dirs = {d.name: d for d in faults_root.iterdir() if d.is_dir() and d.name in labels}
    if not fault_dirs:
        raise FileNotFoundError(f"no fault run directories in {faults_root}")
    clean_dirs = clean_dir if isinstance(clean_dir, list) else [clean_dir]
    v2 = any(lab.get("study") == "fault-study-v2" for lab in labels.values())
    extra: dict[str, Any] = {}
    if v2:
        from doctor.faultscore_v2 import label_rules

        rules = label_rules()
        body = score(fault_dirs, clean_dirs, labels, rules, {k: v[1] for k, v in rules.items()}, {})
        extra = {
            "title": "Fault study v2: detector precision and recall",
            "labelled_on": "2026-12-24",
        }
    else:
        body = score(fault_dirs, clean_dirs, labels)
    all_traces = [t for d in [*fault_dirs.values(), *clean_dirs] for t in load_traces(d)]
    cost = round(sum(t.run.cost_usd or 0 for t in all_traces if t.run.config_id != "baseline"), 6)
    date = datetime.now(UTC).strftime("%Y-%m-%d")
    payload = {
        **extra,
        "study": "fault-study-v2" if v2 else "fault-study",
        "script": "doctor score-faults",
        "git_commit": git_commit,
        "date": date,
        "models": sorted({t.run.model for t in all_traces if t.run.model}),
        "provider": "anthropic",
        "n_tasks": len({t.run.task_id for t in all_traces}),
        "n_runs_per_task": None,
        "arms": sorted(fault_dirs) + ["clean (baseline)"],
        "frozen": False,
        "held_out": False,
        "cost_usd": cost,
        "rows": body["per_fault"],
        "clean": body["clean"],
        "summary": body["summary"],
    }
    reps = Counter((t.run.task_id, t.run.config_id) for t in all_traces)
    payload["n_runs_per_task"] = max(reps.values()) if reps else 0
    out_dir.mkdir(parents=True, exist_ok=True)
    payload["name"] = name
    payload["note"] = note
    (out_dir / f"{date}-{name}.json").write_text(json.dumps(payload, indent=2) + "\n")
    md = render(payload)
    if note:
        md = md.replace("\n\n", f"\n\n> {note}\n\n", 1)
    (out_dir / f"{name}.md").write_text(md)
    return payload
