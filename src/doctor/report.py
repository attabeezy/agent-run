"""Report: run the detectors over traces and write report.md and findings.json."""

from __future__ import annotations

import json
from dataclasses import asdict
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from doctor import detectors as d
from doctor.detectors import Finding, run_detectors
from doctor.normalize import Trace, load_traces
from doctor.record import redact_text

SEVERITY_RANK = {"high": 0, "medium": 1, "low": 2}
FIXTURE_LABEL = (
    "FIXTURE: this report analyses a hand-written trace from tests/fixtures/, "
    "not a recorded agent run."
)


def thresholds() -> dict[str, Any]:
    return {
        "chars_per_token": d.CHARS_PER_TOKEN,
        "d3_max_result_chars": d.D3_MAX_RESULT_CHARS,
        "d6_max_period": d.D6_MAX_PERIOD,
        "d6_min_repeats": d.D6_MIN_REPEATS,
        "d6_tail_calls": d.D6_TAIL_CALLS,
        "severity_high_tokens": d.SEVERITY_HIGH,
        "severity_medium_tokens": d.SEVERITY_MEDIUM,
    }


# Outcome detectors flag a failed run, not waste inside a run. Their "waste" is the whole
# run, which would always top a waste ranking, so they are listed in their own section.
OUTCOME_DETECTORS = {"D9"}


def rank(findings: list[Finding]) -> list[Finding]:
    """Outcome findings first, then waste findings by estimated wasted tokens."""
    return sorted(
        findings,
        key=lambda f: (
            f.detector not in OUTCOME_DETECTORS,
            -f.estimated_wasted_tokens,
            SEVERITY_RANK.get(f.severity, 3),
            f.detector,
        ),
    )


def analyse_traces(traces: list[Trace]) -> list[Finding]:
    out: list[Finding] = []
    for tr in traces:
        out.extend(run_detectors(tr))
    return rank(out)


def findings_payload(
    traces: list[Trace], findings: list[Finding], source: str, fixture: bool
) -> dict[str, Any]:
    return {
        "version": 1,
        "generated_at": datetime.now(UTC).isoformat(),
        "source": source,
        "fixture": fixture,
        "thresholds": thresholds(),
        "runs": [asdict(t.run) for t in traces],
        "findings": [f.to_dict() for f in findings],
    }


def _fmt(n: float | int | None) -> str:
    if n is None:
        return "-"
    if isinstance(n, float):
        return f"{n:.6f}"
    return f"{n:,}"


def dedup_waste(findings: list[dict[str, Any]]) -> int:
    """Waste with overlaps removed: each finding's estimate is spread evenly over its turns,
    and each (run, turn) counts only the largest share among findings citing it."""
    best: dict[tuple[str, int], float] = {}
    for f in findings:
        if not f["turns"]:
            continue
        share = f["estimated_wasted_tokens"] / len(f["turns"])
        for t in f["turns"]:
            key = (f["run_id"], t)
            best[key] = max(best.get(key, 0.0), share)
    return round(sum(best.values()))


def _finding_md(i: int, f: dict[str, Any], label: str) -> list[str]:
    turns = ", ".join(str(t) for t in f["turns"])
    return [
        f"### {i}. {f['detector']} {f['title']}",
        "",
        f"- Run `{f['run_id']}`, turns {turns}. Severity {f['severity']}, "
        f"confidence {f['confidence']}.",
        f"- {label}: {f['estimated_wasted_tokens']:,} tokens. Method: {f['estimation_method']}.",
        "- Evidence:",
        *[f"  - {e}" for e in f["evidence"]],
        f"- Cause: {f['cause']}",
        f"- Suggested change: {f['suggested_change']}",
        *_review_md(f.get("review")),
        "",
    ]


def _review_md(r: dict[str, Any] | None) -> list[str]:
    if not r:
        return []
    verdict = "agrees with the rule" if r["agrees_with_rule"] else "disagrees with the rule"
    turns = ", ".join(str(t) for t in r["evidence_turns"])
    return [
        f"- Model review ({r['model']}, {verdict}, confidence {r['confidence']}, turns {turns}):",
        f"  - Cause: {r['cause']}",
        f"  - Change ({r['change_target']}): {r['suggested_change']}",
    ]


def render_markdown(payload: dict[str, Any]) -> str:
    findings = payload["findings"]
    outcome = [f for f in findings if f["detector"] in OUTCOME_DETECTORS]
    waste = [f for f in findings if f["detector"] not in OUTCOME_DETECTORS]
    runs = payload["runs"]
    total = sum(f["estimated_wasted_tokens"] for f in waste)
    dedup = dedup_waste(waste)
    out = ["# Agent run doctor report", ""]
    if payload["fixture"]:
        out += [f"> {FIXTURE_LABEL}", ""]
    out += [
        f"Source: `{payload['source']}`. Runs: {len(runs)}. Findings: {len(findings)} "
        f"({len(outcome)} failed-run, {len(waste)} waste). Estimated wasted tokens: "
        f"{dedup:,} deduplicated by turn ({total:,} if overlapping findings are summed). "
        "Each finding's estimate and method are listed below.",
        "",
        "## Runs",
        "",
        "| run_id | task | config | model | outcome | turns | cost_usd | input tok | output tok |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for r in runs:
        u = r.get("usage") or {}
        out.append(
            f"| {r['run_id']} | {r['task_id']} | {r['config_id']} | {r['model']} | "
            f"{r['outcome']} | {r['num_turns']} | {_fmt(r['cost_usd'])} | "
            f"{_fmt(u.get('input_tokens'))} | {_fmt(u.get('output_tokens'))} |"
        )
    out += ["", "## Failed runs (ranked separately from waste)", ""]
    if not outcome:
        out += ["None flagged.", ""]
    for i, f in enumerate(outcome, 1):
        out += _finding_md(i, f, "Tokens spent on the failed run")
    out += ["## Waste findings, ranked by estimated waste", ""]
    if not waste:
        out += ["No waste detector fired.", ""]
    for i, f in enumerate(waste, 1):
        out += _finding_md(i, f, "Estimated waste")
    out += ["## Detector thresholds", ""]
    out += [f"- {k}: {v:,}" for k, v in payload["thresholds"].items()]
    out += [
        "",
        "Causes and suggested changes come from rule templates; a model review, when present, "
        "reads only the flagged span and is marked as such.",
        "",
    ]
    return "\n".join(out)


def analyse(
    path: str | Path, out_dir: str | Path, *, fixture: bool = False, source: str | None = None
) -> dict[str, Any]:
    """Analyse a trace file or directory; write report.md and findings.json to out_dir."""
    traces = load_traces(path)
    findings = analyse_traces(traces)
    source = source or redact_text(str(path), str(Path.home()))
    payload = findings_payload(traces, findings, source, fixture)
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "findings.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    (out / "report.md").write_text(render_markdown(payload), encoding="utf-8")
    return payload
