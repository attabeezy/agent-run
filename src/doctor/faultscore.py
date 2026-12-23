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
from doctor.normalize import load_traces


def _rate(p: int, n: int) -> str:
    return f"{p} of {n} ({100 * p / n:.0f}%)" if n else "n/a"


def score(
    fault_dirs: dict[str, Path], clean_dir: Path, labels: dict[str, dict[str, Any]]
) -> dict[str, Any]:
    per_fault = []
    tp = tp_lenient = total_findings = 0
    for fid, d in sorted(fault_dirs.items()):
        lab = labels[fid]
        expected = set(lab["expected_detectors"])
        lenient = expected | set(lab.get("also_possible", []))
        traces = load_traces(d)
        detected = 0
        fired = Counter()
        for t in traces:
            found = run_detectors(t)
            names = {f.detector for f in found}
            fired.update(names)
            detected += bool(names & expected)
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
                "runs_with_detector": dict(sorted(fired.items())),
                "passes": sum(1 for t in traces if t.run.grade_passed),
                "cost_usd": round(sum(t.run.cost_usd or 0 for t in traces), 6),
            }
        )
    clean = load_traces(clean_dir)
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
        "# Fault study: detector precision and recall",
        "",
        f"Model: {', '.join(payload['models'])}. Date: {payload['date']}. Commit: "
        f"{payload['git_commit']}. Labels written 2026-12-23 before any run. Run-level, strict "
        "(primary labels); lenient precision also accepts each fault's also_possible labels.",
        "",
        f"- Recall: {s['recall_runs']} faulty runs; faults detected in at least one run: "
        f"{s['faults_detected']}.",
        f"- Precision: {s['precision']} of findings (lenient {s['precision_lenient']}).",
        f"- Clean runs: {c['runs']}, findings {c['findings']} "
        f"({c['false_alarms_per_clean_run']} per clean run), by detector {c['by_detector']}.",
        "",
        "| fault | expected | runs | detected (recall) | runs per detector fired | pass | cost |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for r in payload["rows"]:
        exp = ", ".join(r["expected"])
        if not r["expected_implemented"]:
            exp += " (not implemented)"
        fired = ", ".join(f"{k}:{v}" for k, v in r["runs_with_detector"].items()) or "none"
        out.append(
            f"| {r['fault']} | {exp} | {r['runs']} | {r['recall']} | {fired} | "
            f"{r['passes']} of {r['runs']} | ${r['cost_usd']:.6f} |"
        )
    out += ["", "Misses and false alarms are listed as measured; labels were not changed.", ""]
    return "\n".join(out)


def write_scores(
    faults_root: Path,
    clean_dir: Path,
    labels_dir: Path,
    out_dir: Path,
    git_commit: str = "unknown",
) -> dict[str, Any]:
    labels = {p.stem: json.loads(p.read_text()) for p in labels_dir.glob("*.json")}
    fault_dirs = {d.name: d for d in faults_root.iterdir() if d.is_dir() and d.name in labels}
    if not fault_dirs:
        raise FileNotFoundError(f"no fault run directories in {faults_root}")
    body = score(fault_dirs, clean_dir, labels)
    all_traces = [t for d in [*fault_dirs.values(), clean_dir] for t in load_traces(d)]
    cost = round(sum(t.run.cost_usd or 0 for t in all_traces if t.run.config_id != "baseline"), 6)
    date = datetime.now(UTC).strftime("%Y-%m-%d")
    payload = {
        "study": "fault-study",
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
    (out_dir / f"{date}-fault-study.json").write_text(json.dumps(payload, indent=2) + "\n")
    (out_dir / "fault-study.md").write_text(render(payload))
    return payload
