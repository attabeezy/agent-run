"""Turn a directory of recorded traces into a results/ study file (_shared/RESULTS_FORMAT.md).

Writes results/<study>/<date>-<name>.json, a rendered .md table, and redacted copies of the
raw traces under results/<study>/raw/. Refuses to copy a trace that still matches a
redaction pattern after re-redaction would change it (that would mean the recorder missed
something).
"""

from __future__ import annotations

import json
import statistics
import subprocess
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from doctor.detectors import run_detectors
from doctor.live import billed_usage
from doctor.normalize import load_traces, read_jsonl
from doctor.record import redact

REPO_ROOT = Path(__file__).resolve().parents[2]


def git_commit() -> str:
    try:
        sha = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
        dirty = subprocess.run(
            # ledger.csv is appended by the sweep itself, so it does not count as dirty
            ["git", "status", "--porcelain", "--untracked-files=no", "--", ".", ":!ledger.csv"],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
        return sha + ("-dirty" if dirty else "")
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def check_redacted(path: Path) -> list[dict[str, Any]]:
    """Return the trace lines, raising if redaction would still change any of them."""
    lines = read_jsonl(path)
    home = str(Path.home())
    for line in lines:
        if redact(line, home) != line:
            raise ValueError(f"{path.name}: line {line.get('seq')} is not fully redacted")
    return lines


def run_row(trace, lines: list[dict[str, Any]]) -> dict[str, Any]:
    result = next((x for x in lines if x["type"] == "result"), {})
    billed = billed_usage(result) or {}
    findings = run_detectors(trace)
    return {
        "run_id": trace.run.run_id,
        "task_id": trace.run.task_id,
        "config_id": trace.run.config_id,
        "model": trace.run.model,
        "outcome": trace.run.outcome,
        "passed": trace.run.grade_passed,
        "subtype": trace.run.result_subtype,
        "num_turns": trace.run.num_turns,
        "tool_calls": len(trace.tool_calls()),
        "duration_ms": trace.run.duration_ms,
        "cost_usd": trace.run.cost_usd,
        "result_usage": trace.run.usage,
        "billed_usage": billed,
        "findings": [f.detector for f in findings],
    }


def summarize(rows: list[dict[str, Any]]) -> dict[str, Any]:
    costs = [r["cost_usd"] or 0.0 for r in rows]
    turns = [r["num_turns"] for r in rows]
    lat = [r["duration_ms"] or 0 for r in rows]
    passes = sum(1 for r in rows if r["passed"])
    return {
        "runs": len(rows),
        "passes": passes,
        "pass": f"{passes} of {len(rows)}",
        "cost_total_usd": round(sum(costs), 6),
        "cost_mean_usd": round(statistics.mean(costs), 6) if costs else 0,
        "cost_max_usd": round(max(costs), 6) if costs else 0,
        "turns_median": statistics.median(turns) if turns else 0,
        "turns_max": max(turns) if turns else 0,
        "latency_ms_median": statistics.median(lat) if lat else 0,
        "latency_ms_max": max(lat) if lat else 0,
        "runs_with_findings": sum(1 for r in rows if r["findings"]),
    }


def render_md(payload: dict[str, Any]) -> str:
    s = payload["summary"]
    out = [
        f"# {payload['study']}: {payload['name']}",
        "",
        f"Models: {', '.join(payload['models'])}. Date: {payload['date']}. "
        f"Commit: {payload['git_commit']}. Runs: {s['runs']}. Source: `{payload['script']}`.",
        "",
        f"Pass: {s['pass']}. Cost: ${s['cost_total_usd']:.6f} total, "
        f"${s['cost_mean_usd']:.6f} mean, ${s['cost_max_usd']:.6f} max per run. "
        f"Turns: median {s['turns_median']}, max {s['turns_max']}. "
        f"Latency: median {s['latency_ms_median']} ms, max {s['latency_ms_max']} ms. "
        f"Runs with detector findings: {s['runs_with_findings']} of {s['runs']}.",
        "",
        "| run_id | passed | turns | tool calls | cost_usd | billed input | cache read | "
        "cache write | output | findings |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for r in payload["rows"]:
        b = r["billed_usage"]
        out.append(
            f"| {r['run_id']} | {r['passed']} | {r['num_turns']} | {r['tool_calls']} | "
            f"{(r['cost_usd'] or 0):.6f} | {b.get('input_tokens', '-')} | "
            f"{b.get('cache_read_input_tokens', '-')} | "
            f"{b.get('cache_creation_input_tokens', '-')} | {b.get('output_tokens', '-')} | "
            f"{', '.join(r['findings']) or 'none'} |"
        )
    return "\n".join(out) + "\n"


def write_study(
    run_dir: str | Path,
    study: str,
    name: str,
    *,
    held_out: bool = False,
    frozen: bool = False,
    out_root: Path | None = None,
) -> dict[str, Any]:
    run_dir = Path(run_dir)
    files = sorted(run_dir.glob("*.jsonl"))
    if not files:
        raise FileNotFoundError(f"no traces in {run_dir}")
    all_lines = {f: check_redacted(f) for f in files}
    traces = load_traces(run_dir)
    rows = [run_row(t, all_lines[Path(t.path)]) for t in traces]
    date = datetime.now(UTC).strftime("%Y-%m-%d")
    out = (out_root or REPO_ROOT / "results") / study
    raw = out / "raw"
    raw.mkdir(parents=True, exist_ok=True)
    for f, lines in all_lines.items():
        (raw / f.name).write_text("".join(json.dumps(x) + "\n" for x in lines), encoding="utf-8")
    payload = {
        "study": study,
        "name": name,
        "script": f"doctor results {run_dir.name} --study {study} --name {name}",
        "git_commit": git_commit(),
        "date": date,
        "models": sorted({r["model"] for r in rows if r["model"]}),
        "provider": "anthropic",
        "n_tasks": len({r["task_id"] for r in rows}),
        "n_runs_per_task": max(
            sum(1 for r in rows if r["task_id"] == t) for t in {r["task_id"] for r in rows}
        ),
        "arms": sorted({r["config_id"] for r in rows}),
        "frozen": frozen,
        "held_out": held_out,
        "cost_usd": round(sum(r["cost_usd"] or 0 for r in rows), 6),
        "rows": rows,
        "summary": summarize(rows),
    }
    (out / f"{date}-{name}.json").write_text(json.dumps(payload, indent=2) + "\n")
    (out / f"{name}.md").write_text(render_md(payload))
    return payload
