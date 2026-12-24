"""Normalizer: TRACE_FORMAT v1 JSONL -> Step and Run records (spec section 6).

Turn numbering: turn N is the N-th unique assistant message_id in the trace (1-based).
Each turn yields one `model` step carrying that turn's usage once (deduped per message_id).
A tool_call belongs to the turn of its message_id; its tool_result (and any `error` line
that follows) gets the same turn, so evidence can cite one turn number for a call and its
result.

Spec fields are kept as named. Extra fields (seq, tool_use_id, args, result_sha256,
result_preview, text) are added so detectors can show evidence; they come from the trace.
"""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

from doctor.record import USAGE_KEYS


@dataclass
class Step:
    run_id: str
    turn: int
    kind: str  # model, tool_call, tool_result, error
    tool_name: str | None = None
    args_hash: str | None = None
    result_chars: int = 0
    is_error: bool = False
    input_tokens: int = 0
    output_tokens: int = 0
    cache_read_tokens: int = 0
    timestamp: str = ""
    # extras for evidence
    seq: int = 0
    tool_use_id: str | None = None
    args: dict[str, Any] | None = None
    result_sha256: str | None = None
    result_preview: str = ""
    text: str = ""
    # Claude Code replaces large tool results with "<persisted-output>": the full text goes
    # to a file and the model sees a ~2KB preview. persisted_chars is the reported full size.
    persisted_chars: int = 0
    preview_body_sha: str | None = None


@dataclass
class Run:
    run_id: str
    task_id: str | None
    config_id: str | None
    model: str | None
    num_turns: int
    duration_ms: int | None
    cost_usd: float | None
    outcome: str  # pass, fail, budget, error, ungraded
    stop_reason: str | None
    # extras
    result_subtype: str | None = None
    final_text: str = ""
    grade_passed: bool | None = None
    usage: dict[str, int] = field(default_factory=dict)
    max_turns: int | None = None
    billed_usage: dict[str, int] = field(default_factory=dict)  # from model_usage


@dataclass
class Trace:
    run: Run
    steps: list[Step]
    path: str | None = None

    def tool_calls(self) -> list[Step]:
        return [s for s in self.steps if s.kind == "tool_call"]

    def result_for(self, call: Step) -> Step | None:
        for s in self.steps:
            if s.kind == "tool_result" and s.tool_use_id == call.tool_use_id:
                return s
        return None

    def model_step(self, turn: int) -> Step | None:
        for s in self.steps:
            if s.kind == "model" and s.turn == turn:
                return s
        return None

    def to_dict(self) -> dict[str, Any]:
        return {"run": asdict(self.run), "steps": [asdict(s) for s in self.steps]}


def read_jsonl(path: str | Path) -> list[dict[str, Any]]:
    out = []
    for n, raw in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        if not raw.strip():
            continue
        try:
            out.append(json.loads(raw))
        except json.JSONDecodeError as exc:
            raise ValueError(f"{path}:{n}: invalid JSON line") from exc
    return out


def outcome_for(result: dict[str, Any] | None, grade: dict[str, Any] | None) -> str:
    """pass/fail from a grade line; otherwise budget, error, or ungraded.

    A run stopped by a limit is `budget` (max_budget_usd) or `error` (max_turns, other
    errors) even if graded, because the limit decides the outcome.
    """
    if result is None:
        return "error"
    subtype = result.get("subtype") or ""
    if subtype == "error_max_budget_usd":
        return "budget"
    if subtype.startswith("error") or result.get("is_error"):
        return "error"
    if grade is not None:
        return "pass" if grade.get("passed") else "fail"
    return "ungraded"


_PERSISTED = re.compile(r"^<persisted-output>\s*\nOutput too large \(([\d.]+)\s*(KB|MB)\)")


def persisted_fields(content: str) -> dict[str, Any]:
    """Size and a path-free hash of a Claude Code persisted-output preview, if it is one.

    Size is reported as e.g. "51.8KB"; it is converted with 1 KB = 1,000 chars (unit not
    documented; an estimate). The hash skips the header lines, which contain a file path
    that differs on every call.
    """
    m = _PERSISTED.match(content)
    if not m:
        return {}
    size = float(m.group(1)) * (1_000 if m.group(2) == "KB" else 1_000_000)
    body = content.split("Preview", 1)[-1]
    return {
        "persisted_chars": int(size),
        "preview_body_sha": hashlib.sha256(body.encode()).hexdigest(),
    }


def reconcile_output_tokens(model_steps: list[Step], result_output: int) -> None:
    """Make per-turn output tokens add up to ResultMessage.usage.output_tokens.

    Measured on real runs (2026-12-23, results/probe-5): AssistantMessage.usage carries
    input and cache figures that match ResultMessage exactly once deduped per message_id,
    but its output_tokens is an early streaming snapshot (for example 60 summed vs 296 in
    the result). So per-turn output is rescaled in proportion to the snapshots, or split
    evenly when the snapshots are all zero. Input and cache figures are left as reported.
    """
    seen = sum(s.output_tokens for s in model_steps)
    if not model_steps or result_output <= seen:
        return
    if seen == 0:
        share = [1] * len(model_steps)
        seen = len(model_steps)
    else:
        share = [s.output_tokens for s in model_steps]
    assigned = 0
    for s, w in zip(model_steps, share, strict=True):
        s.output_tokens = result_output * w // seen
        assigned += s.output_tokens
    model_steps[-1].output_tokens += result_output - assigned


def normalize(lines: list[dict[str, Any]], path: str | None = None) -> Trace:
    if not lines:
        raise ValueError("empty trace")
    run_id = lines[0].get("run_id", "")
    start = next((x for x in lines if x["type"] == "run_start"), {})
    result = next((x for x in lines if x["type"] == "result"), None)
    grade = next((x for x in lines if x["type"] == "grade"), None)

    steps: list[Step] = []
    turn_of_msg: dict[str, int] = {}
    model_steps: dict[int, Step] = {}
    turn_of_call: dict[str, int] = {}
    turn = 0
    last_turn = 0

    for x in lines:
        t = x["type"]
        if t == "assistant":
            mid = x.get("message_id") or f"__seq_{x['seq']}"
            usage = x.get("usage") or {}
            if mid not in turn_of_msg:
                turn += 1
                turn_of_msg[mid] = turn
                step = Step(run_id, turn, "model", timestamp=x.get("ts", ""), seq=x["seq"])
                model_steps[turn] = step
                steps.append(step)
            step = model_steps[turn_of_msg[mid]]
            # usage repeats across messages of one turn: keep the per-field max (see record)
            step.input_tokens = max(step.input_tokens, int(usage.get("input_tokens") or 0))
            step.output_tokens = max(step.output_tokens, int(usage.get("output_tokens") or 0))
            step.cache_read_tokens = max(
                step.cache_read_tokens, int(usage.get("cache_read_input_tokens") or 0)
            )
            if x.get("text"):
                step.text = (step.text + "\n" + x["text"]).strip()
            last_turn = turn_of_msg[mid]
        elif t == "tool_call":
            mid = x.get("message_id")
            ct = turn_of_msg.get(mid, last_turn) if mid else last_turn
            turn_of_call[x["tool_use_id"]] = ct
            steps.append(
                Step(
                    run_id,
                    ct,
                    "tool_call",
                    tool_name=x.get("tool_name"),
                    args_hash=x.get("args_sha256"),
                    timestamp=x.get("ts", ""),
                    seq=x["seq"],
                    tool_use_id=x["tool_use_id"],
                    args=x.get("args"),
                )
            )
            last_turn = ct
        elif t == "tool_result":
            tid = x.get("tool_use_id")
            call = next((s for s in steps if s.kind == "tool_call" and s.tool_use_id == tid), None)
            steps.append(
                Step(
                    run_id,
                    turn_of_call.get(tid, last_turn),
                    "tool_result",
                    tool_name=call.tool_name if call else None,
                    args_hash=call.args_hash if call else None,
                    result_chars=int(x.get("content_chars") or 0),
                    is_error=bool(x.get("is_error")),
                    timestamp=x.get("ts", ""),
                    seq=x["seq"],
                    tool_use_id=tid,
                    result_sha256=x.get("content_sha256"),
                    result_preview=(x.get("content") or "")[:300],
                    **persisted_fields(x.get("content") or ""),
                )
            )
        elif t == "error":
            steps.append(
                Step(
                    run_id,
                    last_turn,
                    "error",
                    is_error=True,
                    timestamp=x.get("ts", ""),
                    seq=x["seq"],
                    text=f"{x.get('where')}: {x.get('message')}",
                )
            )

    usage = {k: 0 for k in USAGE_KEYS}
    if result and result.get("usage"):
        for k in USAGE_KEYS:
            usage[k] = int(result["usage"].get(k) or 0)
        reconcile_output_tokens(list(model_steps.values()), usage["output_tokens"])
    else:
        for s in model_steps.values():
            usage["input_tokens"] += s.input_tokens
            usage["output_tokens"] += s.output_tokens
            usage["cache_read_input_tokens"] += s.cache_read_tokens

    run = Run(
        run_id=run_id,
        task_id=start.get("task_id"),
        config_id=start.get("config_id"),
        model=start.get("model"),
        num_turns=int(result["num_turns"]) if result else turn,
        duration_ms=result.get("duration_ms") if result else None,
        cost_usd=result.get("total_cost_usd") if result else None,
        outcome=outcome_for(result, grade),
        stop_reason=result.get("stop_reason") if result else None,
        result_subtype=result.get("subtype") if result else None,
        final_text=(result.get("result") or "") if result else "",
        grade_passed=grade.get("passed") if grade else None,
        usage=usage,
        max_turns=start.get("max_turns"),
        billed_usage=billed_from_model_usage(result),
    )
    return Trace(run, steps, path)


MODEL_USAGE_KEYS = {
    "input_tokens": "inputTokens",
    "output_tokens": "outputTokens",
    "cache_read_input_tokens": "cacheReadInputTokens",
    "cache_creation_input_tokens": "cacheCreationInputTokens",
}


def billed_from_model_usage(result: dict[str, Any] | None) -> dict[str, int]:
    """Token totals summed over ResultMessage.model_usage; {} if absent.

    Measured 2026-12-23: model_usage includes about 1,240 input tokens per run that
    ResultMessage.usage omits, and matches total_cost_usd when repriced.
    """
    mu = (result or {}).get("model_usage")
    if not mu:
        return {}
    return {k: sum(int(m.get(v) or 0) for m in mu.values()) for k, v in MODEL_USAGE_KEYS.items()}


def load_trace(path: str | Path) -> Trace:
    return normalize(read_jsonl(path), str(path))


def load_traces(path: str | Path) -> list[Trace]:
    """Load one .jsonl file, or every .jsonl file in a directory (sorted, non-recursive)."""
    p = Path(path)
    if p.is_file():
        return [load_trace(p)]
    files = sorted(p.glob("*.jsonl"))
    if not files:
        raise FileNotFoundError(f"no .jsonl traces in {p}")
    return [load_trace(f) for f in files]
