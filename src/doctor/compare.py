"""Compare two sets of recorded runs (baseline vs revised): compare.md and compare.json.

Per arm: pass count, turns (median, max), billed tokens, cost (total, mean, max), latency
(median, max) and detector findings by pattern. Per task: pass counts in each arm, with
gains and regressions listed. Rates are always shown with counts.
"""

from __future__ import annotations

import json
import statistics
from collections import Counter
from pathlib import Path
from typing import Any

from doctor.detectors import run_detectors
from doctor.normalize import Trace, load_traces, read_jsonl


def _billed(trace: Trace) -> dict[str, int]:
    """Billed tokens from model_usage when present, else ResultMessage usage."""
    if trace.path:
        result = next((x for x in read_jsonl(trace.path) if x["type"] == "result"), None)
        mu = (result or {}).get("model_usage")
        if mu:
            keys = {
                "input_tokens": "inputTokens",
                "output_tokens": "outputTokens",
                "cache_read_input_tokens": "cacheReadInputTokens",
                "cache_creation_input_tokens": "cacheCreationInputTokens",
            }
            return {k: sum(int(m.get(v) or 0) for m in mu.values()) for k, v in keys.items()}
    return dict(trace.run.usage)


def arm_stats(traces: list[Trace]) -> dict[str, Any]:
    n = len(traces)
    graded = [t for t in traces if t.run.grade_passed is not None]
    passes = sum(1 for t in graded if t.run.grade_passed)
    turns = [t.run.num_turns for t in traces]
    costs = [t.run.cost_usd or 0.0 for t in traces]
    lat = [t.run.duration_ms or 0 for t in traces]
    tokens = Counter()
    for t in traces:
        tokens.update(_billed(t))
    findings = Counter(f.detector for t in traces for f in run_detectors(t))
    return {
        "runs": n,
        "graded": len(graded),
        "passes": passes,
        "turns": turns,
        "turns_median": statistics.median(turns) if turns else 0,
        "turns_max": max(turns, default=0),
        "cost_total_usd": round(sum(costs), 6),
        "cost_mean_usd": round(sum(costs) / n, 6) if n else 0,
        "cost_max_usd": round(max(costs, default=0), 6),
        "latency_ms_median": statistics.median(lat) if lat else 0,
        "latency_ms_max": max(lat, default=0),
        "tokens": dict(tokens),
        "outcomes": dict(Counter(t.run.outcome for t in traces)),
        "findings": dict(sorted(findings.items())),
        "configs": sorted({t.run.config_id or "?" for t in traces}),
    }


def per_task(a: list[Trace], b: list[Trace]) -> list[dict[str, Any]]:
    def tally(traces: list[Trace]) -> dict[str, list[int]]:
        out: dict[str, list[int]] = {}
        for t in traces:
            if t.run.grade_passed is None:
                continue
            p, n = out.setdefault(t.run.task_id or "?", [0, 0])
            out[t.run.task_id or "?"] = [p + int(bool(t.run.grade_passed)), n + 1]
        return out

    ta, tb = tally(a), tally(b)
    rows = []
    for task in sorted(set(ta) | set(tb)):
        pa, na = ta.get(task, [0, 0])
        pb, nb = tb.get(task, [0, 0])
        ra = pa / na if na else None
        rb = pb / nb if nb else None
        change = "n/a"
        if ra is not None and rb is not None:
            change = "gain" if rb > ra else "regression" if rb < ra else "same"
        rows.append({"task_id": task, "a": [pa, na], "b": [pb, nb], "change": change})
    return rows


def _pct(p: int, n: int) -> str:
    return f"{p} of {n} ({100 * p / n:.0f}%)" if n else "not graded"


def render(payload: dict[str, Any]) -> str:
    a, b = payload["a"], payload["b"]
    la, lb = payload["label_a"], payload["label_b"]

    def row(name: str, fa, fb) -> str:
        return f"| {name} | {fa} | {fb} |"

    detectors = sorted(set(a["findings"]) | set(b["findings"]))
    out = [
        f"# Compare: {la} vs {lb}",
        "",
        f"Runs: {a['runs']} vs {b['runs']}. Configs: {', '.join(a['configs'])} vs "
        f"{', '.join(b['configs'])}.",
        "",
        f"| metric | {la} | {lb} |",
        "| --- | --- | --- |",
        row("pass", _pct(a["passes"], a["graded"]), _pct(b["passes"], b["graded"])),
        row(
            "turns median / max",
            f"{a['turns_median']} / {a['turns_max']}",
            f"{b['turns_median']} / {b['turns_max']}",
        ),
        row("cost total", f"${a['cost_total_usd']:.6f}", f"${b['cost_total_usd']:.6f}"),
        row(
            "cost mean / max per run",
            f"${a['cost_mean_usd']:.6f} / ${a['cost_max_usd']:.6f}",
            f"${b['cost_mean_usd']:.6f} / ${b['cost_max_usd']:.6f}",
        ),
        row(
            "latency median / max (ms)",
            f"{a['latency_ms_median']} / {a['latency_ms_max']}",
            f"{b['latency_ms_median']} / {b['latency_ms_max']}",
        ),
    ]
    for k in (
        "input_tokens",
        "cache_creation_input_tokens",
        "cache_read_input_tokens",
        "output_tokens",
    ):
        out.append(row(k, f"{a['tokens'].get(k, 0):,}", f"{b['tokens'].get(k, 0):,}"))
    for d in detectors:
        out.append(row(f"findings {d}", a["findings"].get(d, 0), b["findings"].get(d, 0)))
    tasks = payload["tasks"]
    gains = [t["task_id"] for t in tasks if t["change"] == "gain"]
    regs = [t["task_id"] for t in tasks if t["change"] == "regression"]
    out += [
        "",
        f"Gains: {', '.join(gains) or 'none'}. Regressions: {', '.join(regs) or 'none'}.",
        "",
        f"| task | {la} pass | {lb} pass | change |",
        "| --- | --- | --- | --- |",
    ]
    for t in tasks:
        out.append(
            f"| {t['task_id']} | {t['a'][0]} of {t['a'][1]} | {t['b'][0]} of {t['b'][1]} | "
            f"{t['change']} |"
        )
    out += ["", "Findings rows count detector findings across all runs in the arm.", ""]
    return "\n".join(out)


def compare(dir_a: str | Path, dir_b: str | Path, out_dir: str | Path) -> dict[str, Any]:
    ta, tb = load_traces(dir_a), load_traces(dir_b)
    payload = {
        "label_a": Path(dir_a).name,
        "label_b": Path(dir_b).name,
        "a": arm_stats(ta),
        "b": arm_stats(tb),
        "tasks": per_task(ta, tb),
    }
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "compare.json").write_text(json.dumps(payload, indent=2) + "\n")
    (out / "compare.md").write_text(render(payload))
    return payload
