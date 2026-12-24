"""Rule detectors: deterministic plain-Python checks over a normalized Trace. No model calls.

Each detector takes a Trace and returns a list of Finding records (spec section 6).
Thresholds are module constants so they can be cited and tuned in one place.

Token estimates
---------------
Tool results are counted at CHARS_PER_TOKEN characters per token (a rough English/code
average, stated as an estimate, not a tokenizer count). A tool call's own cost is the
output tokens of the model turn that issued it, split evenly across the calls in that
turn. Unless a detector says otherwise, `estimated_wasted_tokens` is a lower bound: a
wasted result is counted once, although it stays in context and is re-read on every later
turn (with prompt caching most of that re-read is billed at 0.1x).
"""

from __future__ import annotations

import re
from collections.abc import Callable
from dataclasses import asdict, dataclass, field
from typing import Any

from doctor.normalize import Step, Trace

CHARS_PER_TOKEN = 4

# D3: a single tool result above this many characters (~5,000 tokens) is oversized.
D3_MAX_RESULT_CHARS = 20_000
# D6: an exact cycle of (tool, args) signatures of period 1..D6_MAX_PERIOD repeated at
# least D6_MIN_REPEATS times in a row is a loop.
D6_MAX_PERIOD = 4
D6_MIN_REPEATS = 3
# D6: when a run stops on a turn or budget limit, the last D6_TAIL_CALLS calls are cited.
D6_TAIL_CALLS = 6
# Severity from estimated waste (tokens). D9 is always high.
SEVERITY_HIGH = 5_000
SEVERITY_MEDIUM = 1_000

# D5: error text that indicates a schema or argument validation failure.
D5_PATTERN = re.compile(
    r"input validation error|validation error|invalid (argument|parameter|input|value)"
    r"|is a required property|missing required|required (argument|parameter|field)"
    r"|unexpected (keyword )?argument|unknown (argument|parameter|field)"
    r"|is not of type|must be (an? )?(integer|string|number|boolean|array|object)"
    r"|additional properties are not allowed|does not match '|does not match the required format",
    re.IGNORECASE,
)
# D9: an answer that admits failure or uncertainty does not count as claiming success.
# Applied to the ANSWER: line when there is one (the repo_qa prompt asks for it and allows
# "not found"), otherwise to the last line of the reply, so a hedge word in the reasoning
# does not hide a confident wrong answer.
D9_HEDGE_PATTERN = re.compile(
    r"could not|couldn't|unable to|cannot determine|can't determine|not sure|i don't know"
    r"|do not know|was not able|wasn't able|no answer|insufficient (information|evidence)"
    r"|^\W*not found\W*$|^\W*unknown\W*$",
    re.IGNORECASE,
)
_ANSWER_LINE = re.compile(r"^\s*\**ANSWER\**\s*:\s*(.+?)\s*$", re.IGNORECASE | re.MULTILINE)


def final_answer(text: str) -> str:
    """The last ANSWER: line's value, else the last non-empty line."""
    hits = _ANSWER_LINE.findall(text or "")
    if hits:
        return hits[-1].strip()
    lines = [x for x in (text or "").splitlines() if x.strip()]
    return lines[-1].strip() if lines else ""


@dataclass
class Finding:
    detector: str
    severity: str  # high, medium, low
    turns: list[int]
    evidence: list[str]
    estimated_wasted_tokens: int
    cause: str
    suggested_change: str
    confidence: str  # high, medium, low
    # extras
    run_id: str = ""
    title: str = ""
    estimation_method: str = ""
    data: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def result_tokens(result: Step | None) -> int:
    return (result.result_chars // CHARS_PER_TOKEN) if result else 0


def same_result(a: Step, b: Step) -> bool:
    """Same content hash, or the same persisted-output preview (whose header path varies)."""
    if a.result_sha256 == b.result_sha256:
        return True
    return bool(
        a.preview_body_sha
        and a.preview_body_sha == b.preview_body_sha
        and a.persisted_chars == b.persisted_chars
    )


def call_output_share(trace: Trace, call: Step) -> int:
    """Output tokens of the issuing turn divided by the number of calls in that turn."""
    model = trace.model_step(call.turn)
    if model is None:
        return 0
    n = sum(1 for s in trace.steps if s.kind == "tool_call" and s.turn == call.turn)
    return model.output_tokens // max(n, 1)


def call_cost(trace: Trace, call: Step) -> int:
    return call_output_share(trace, call) + result_tokens(trace.result_for(call))


def severity_for(tokens: int) -> str:
    if tokens >= SEVERITY_HIGH:
        return "high"
    if tokens >= SEVERITY_MEDIUM:
        return "medium"
    return "low"


def _short_tool(name: str | None) -> str:
    return (name or "?").split("__")[-1]


def _describe(call: Step) -> str:
    return f"turn {call.turn}: {_short_tool(call.tool_name)}({call.args})"


# ---------------------------------------------------------------- D1 repeated identical call


def detect_d1(trace: Trace) -> list[Finding]:
    """D1: the same tool with the same args hash called 2+ times with no state change.

    No state change means every repeat returned the same result hash as the first call.
    A repeat whose result differs is treated as a legitimate re-check of changed state.
    Calls whose earlier copy errored are left to D2 (retry without change). Copies issued in
    the same model turn as the first call (parallel tool use) are not counted as repeats.
    Waste: call_cost of every repeat after the first.
    """
    groups: dict[tuple[str | None, str | None], list[Step]] = {}
    for call in trace.tool_calls():
        groups.setdefault((call.tool_name, call.args_hash), []).append(call)
    findings = []
    for (name, _), calls in groups.items():
        if len(calls) < 2:
            continue
        first_res = trace.result_for(calls[0])
        if first_res is None or first_res.is_error:
            continue
        repeats = []
        for c in calls[1:]:
            if c.turn == calls[0].turn:
                continue  # issued in parallel with the first call, before its result was seen
            r = trace.result_for(c)
            if r is not None and not r.is_error and same_result(r, first_res):
                repeats.append(c)
        if not repeats:
            continue
        waste = sum(call_cost(trace, c) for c in repeats)
        turns = sorted({calls[0].turn, *(c.turn for c in repeats)})
        findings.append(
            Finding(
                detector="D1",
                severity=severity_for(waste),
                turns=turns,
                evidence=[_describe(calls[0]) + " first call"]
                + [_describe(c) + " identical args, identical result" for c in repeats],
                estimated_wasted_tokens=waste,
                cause=f"{_short_tool(name)} was called {len(repeats) + 1} times with the same "
                "arguments and returned the same result each time.",
                suggested_change="Tell the agent in the tool description that results persist "
                "for the run, or cache the result in the tool and say so in the result.",
                confidence="high",
                run_id=trace.run.run_id,
                title=f"Repeated identical call to {_short_tool(name)}",
                estimation_method="sum over repeats of (issuing-turn output tokens / calls in "
                f"turn) + result chars / {CHARS_PER_TOKEN}; each result counted once",
                data={"tool": name, "repeats": len(repeats)},
            )
        )
    return findings


# ---------------------------------------------------------------- D2 retry without change


def detect_d2(trace: Trace) -> list[Finding]:
    """D2: a call that errored, followed by the next call to the same tool with the same args.

    Waste: call_cost of each unchanged retry.
    """
    calls = trace.tool_calls()
    findings = []
    seen: set[str | None] = set()
    for i, call in enumerate(calls):
        res = trace.result_for(call)
        if res is None or not res.is_error or call.tool_use_id in seen:
            continue
        chain = [call]
        cur = call
        for nxt in calls[i + 1 :]:
            if nxt.tool_name != cur.tool_name or nxt.turn == cur.turn:
                continue  # a call in the same turn was issued before the error was seen
            if nxt.args_hash != cur.args_hash:
                break
            chain.append(nxt)
            seen.add(nxt.tool_use_id)
            nres = trace.result_for(nxt)
            if nres is None or not nres.is_error:
                break
            cur = nxt
        retries = chain[1:]
        if not retries:
            continue
        waste = sum(call_cost(trace, c) for c in retries)
        err = res.result_preview.splitlines()[0][:160] if res.result_preview else ""
        findings.append(
            Finding(
                detector="D2",
                severity=severity_for(waste),
                turns=sorted({c.turn for c in chain}),
                evidence=[_describe(call) + f" error: {err!r}"]
                + [_describe(c) + " retried with identical args" for c in retries],
                estimated_wasted_tokens=waste,
                cause=f"{_short_tool(call.tool_name)} failed and the agent retried the same call "
                f"{len(retries)} time(s); the error did not tell it what to change.",
                suggested_change="Return errors that name the bad argument and a valid "
                "alternative (for example the closest existing path).",
                confidence="high",
                run_id=trace.run.run_id,
                title=f"Retry without change on {_short_tool(call.tool_name)}",
                estimation_method="sum over unchanged retries of (issuing-turn output tokens / "
                f"calls in turn) + result chars / {CHARS_PER_TOKEN}",
                data={"tool": call.tool_name, "retries": len(retries), "error": err},
            )
        )
    return findings


# ---------------------------------------------------------------- D3 oversized tool result


def detect_d3(trace: Trace, max_chars: int = D3_MAX_RESULT_CHARS) -> list[Finding]:
    """D3: a tool result longer than max_chars characters.

    Waste: (result_chars - max_chars) / CHARS_PER_TOKEN per oversized result, counted once.
    If Claude Code persisted the result to a file (persisted_chars), the model saw only a
    preview, so nothing extra was ingested: waste is 0 and the finding says the agent could
    not see the result (it may re-call the tool, which D1 then catches).
    """
    findings = []
    for res in trace.steps:
        size = max(res.result_chars, res.persisted_chars)
        if res.kind != "tool_result" or size <= max_chars:
            continue
        persisted = res.persisted_chars > res.result_chars
        waste = 0 if persisted else (res.result_chars - max_chars) // CHARS_PER_TOKEN
        call = next(
            (s for s in trace.tool_calls() if s.tool_use_id == res.tool_use_id),
            None,
        )
        desc = _describe(call) if call else f"turn {res.turn}"
        note = (
            f"; the harness saved it to a file and the model saw a {res.result_chars:,}-char "
            "preview"
            if persisted
            else ""
        )
        findings.append(
            Finding(
                detector="D3",
                severity=severity_for(waste) if not persisted else "medium",
                turns=[res.turn],
                evidence=[
                    f"{desc} returned {size:,} chars "
                    f"(~{size // CHARS_PER_TOKEN:,} tokens); threshold {max_chars:,}{note}"
                ],
                estimated_wasted_tokens=waste,
                cause=f"{_short_tool(res.tool_name)} returned a result {size:,} characters "
                "long"
                + (
                    ", too large for the agent to see in full."
                    if persisted
                    else " into the context."
                ),
                suggested_change="Paginate or filter the tool output (page size, line range, "
                "max results) and say in the description how to get the next page.",
                confidence="high",
                run_id=trace.run.run_id,
                title=f"Oversized result from {_short_tool(res.tool_name)}",
                estimation_method=(
                    "0: persisted by the harness, only a preview entered the context"
                    if persisted
                    else f"(result chars - {max_chars}) / {CHARS_PER_TOKEN}, counted once; "
                    "the excess is re-read on every later turn, so this is a lower bound"
                ),
                data={"tool": res.tool_name, "result_chars": size, "persisted": persisted},
            )
        )
    return findings


# ---------------------------------------------------------------- D5 invalid arguments


def detect_d5(trace: Trace) -> list[Finding]:
    """D5: tool results that are errors whose text matches D5_PATTERN (schema/validation).

    One finding per tool. Waste: call_cost of each invalid call.
    """
    by_tool: dict[str | None, list[tuple[Step, Step]]] = {}
    for call in trace.tool_calls():
        res = trace.result_for(call)
        if res and res.is_error and D5_PATTERN.search(res.result_preview or ""):
            by_tool.setdefault(call.tool_name, []).append((call, res))
    findings = []
    for name, pairs in by_tool.items():
        waste = sum(call_cost(trace, c) for c, _ in pairs)
        findings.append(
            Finding(
                detector="D5",
                severity=severity_for(waste),
                turns=sorted({c.turn for c, _ in pairs}),
                evidence=[
                    _describe(c) + f" error: {r.result_preview.splitlines()[0][:160]!r}"
                    for c, r in pairs
                ],
                estimated_wasted_tokens=waste,
                cause=f"{_short_tool(name)} was called with arguments that failed validation "
                f"{len(pairs)} time(s).",
                suggested_change="Tighten the input schema (types, enums, required fields) and "
                "add one valid example call to the tool description.",
                confidence="high",
                run_id=trace.run.run_id,
                title=f"Invalid arguments to {_short_tool(name)}",
                estimation_method="sum over invalid calls of (issuing-turn output tokens / calls "
                f"in turn) + result chars / {CHARS_PER_TOKEN}",
                data={"tool": name, "invalid_calls": len(pairs)},
            )
        )
    return findings


# ---------------------------------------------------------------- D6 loop


def _find_cycle(sigs: list[tuple]) -> tuple[int, int, int] | None:
    """Return (start, period, repeats) of the longest exact cycle, or None."""
    best = None
    n = len(sigs)
    for period in range(1, D6_MAX_PERIOD + 1):
        for start in range(n):
            reps = 1
            while start + (reps + 1) * period <= n and (
                sigs[start + reps * period : start + (reps + 1) * period]
                == sigs[start : start + period]
            ):
                reps += 1
            if reps >= D6_MIN_REPEATS and (best is None or reps * period > best[1] * best[2]):
                best = (start, period, reps)
    return best


def detect_d6(trace: Trace) -> list[Finding]:
    """D6: loops.

    Rule (a), confidence high: the sequence of (tool, args hash) signatures contains a cycle
    of period 1..D6_MAX_PERIOD repeated D6_MIN_REPEATS+ times in a row. Waste: call_cost of
    every call after the first cycle.
    Rule (b), confidence medium: the run ended on a turn or budget limit (result subtype
    error_max_turns / error_max_budget_usd) and rule (a) did not fire. Evidence is the last
    D6_TAIL_CALLS calls. Waste: call_cost of those calls (an estimate of the stalled tail).
    """
    calls = trace.tool_calls()
    sigs = [(c.tool_name, c.args_hash) for c in calls]
    cyc = _find_cycle(sigs)
    if cyc:
        start, period, reps = cyc
        loop_calls = calls[start : start + period * reps]
        extra = loop_calls[period:]
        waste = sum(call_cost(trace, c) for c in extra)
        pattern = " -> ".join(_short_tool(c.tool_name) for c in loop_calls[:period])
        return [
            Finding(
                detector="D6",
                severity=severity_for(waste),
                turns=sorted({c.turn for c in loop_calls}),
                evidence=[f"cycle [{pattern}] repeated {reps} times with identical arguments"]
                + [_describe(c) for c in loop_calls[: period * 2]],
                estimated_wasted_tokens=waste,
                cause=f"The agent repeated the same {period}-call sequence {reps} times.",
                suggested_change="Add an explicit stop condition to the system prompt (answer "
                "once the evidence is found) and keep max_turns low.",
                confidence="high",
                run_id=trace.run.run_id,
                title="Loop of identical calls",
                estimation_method="sum over calls after the first cycle of (issuing-turn output "
                f"tokens / calls in turn) + result chars / {CHARS_PER_TOKEN}",
                data={"period": period, "repeats": reps},
            )
        ]
    if trace.run.result_subtype in ("error_max_turns", "error_max_budget_usd"):
        tail = calls[-D6_TAIL_CALLS:]
        waste = sum(call_cost(trace, c) for c in tail)
        return [
            Finding(
                detector="D6",
                severity=severity_for(waste),
                turns=sorted({c.turn for c in tail}),
                evidence=[
                    f"run ended with {trace.run.result_subtype}: SDK num_turns "
                    f"{trace.run.num_turns} of max_turns {trace.run.max_turns}; turn numbers "
                    "below are model turns in this trace (one per API message_id)"
                ]
                + [_describe(c) for c in tail],
                estimated_wasted_tokens=waste,
                cause="The run stopped on a limit instead of finishing; the agent had no "
                "stop condition it could reach.",
                suggested_change="State when to stop and answer (for example: after finding the "
                "line that answers the question, or after N searches with no hit).",
                confidence="medium",
                run_id=trace.run.run_id,
                title="Run ended on a limit",
                estimation_method=f"call_cost of the last {D6_TAIL_CALLS} calls (issuing-turn "
                f"output share + result chars / {CHARS_PER_TOKEN})",
                data={"subtype": trace.run.result_subtype},
            )
        ]
    return []


# ---------------------------------------------------------------- D9 premature finish


def detect_d9(trace: Trace) -> list[Finding]:
    """D9: the run finished normally with an answer but the grader marked it failed.

    Needs a grade line; returns [] for ungraded runs. An answer (see final_answer) that
    hedges or says "not found" is an honest failure, not a premature success claim.
    Tokens: the whole run, input + cache write + cache read + output, from model_usage when
    recorded (it includes tokens ResultMessage.usage omits), else from usage.
    """
    run = trace.run
    if run.grade_passed is not False or run.result_subtype != "success":
        return []
    text = run.final_text.strip()
    answer = final_answer(text)
    if not answer or D9_HEDGE_PATTERN.search(answer):
        return []
    u = run.billed_usage or run.usage
    waste = sum(
        int(u.get(k, 0) or 0)
        for k in (
            "input_tokens",
            "cache_creation_input_tokens",
            "cache_read_input_tokens",
            "output_tokens",
        )
    )
    last_turn = max((s.turn for s in trace.steps), default=run.num_turns)
    verify = [c for c in trace.tool_calls() if _short_tool(c.tool_name) == "run_tests"]
    return [
        Finding(
            detector="D9",
            severity="high",
            turns=[last_turn],
            evidence=[
                f"final answer: {answer[:200]!r}",
                "grader: failed",
                f"verification calls (run_tests): {len(verify)}",
            ],
            estimated_wasted_tokens=waste,
            cause="The agent gave a confident final answer that the grader rejected.",
            suggested_change="Require a verification step before answering (cite the file and "
            "line, or run the relevant test) and allow 'not found' as an answer.",
            confidence="high",
            run_id=run.run_id,
            title="Premature finish",
            estimation_method="whole-run input + cache write + cache read + output tokens "
            "(model_usage when recorded, else ResultMessage usage)",
            data={"final_text": text[:500]},
        )
    ]


DETECTORS: dict[str, Callable[[Trace], list[Finding]]] = {
    "D1": detect_d1,
    "D2": detect_d2,
    "D3": detect_d3,
    "D5": detect_d5,
    "D6": detect_d6,
    "D9": detect_d9,
}


def run_detectors(trace: Trace) -> list[Finding]:
    """Run all detectors on one trace.

    Overlap rule: a D1 finding whose turns all fall inside a high-confidence D6 loop is
    dropped, so the same calls are not counted as waste twice.
    """
    findings: list[Finding] = []
    for fn in DETECTORS.values():
        findings.extend(fn(trace))
    loops = [f for f in findings if f.detector == "D6" and f.confidence == "high"]
    if loops:
        findings = [
            f
            for f in findings
            if not (f.detector == "D1" and any(set(f.turns) <= set(lp.turns) for lp in loops))
        ]
    return findings
