"""FIXTURE builder: hand-written trace specs rendered to TRACE_FORMAT v1 lines.

None of these traces is a recorded run. Each spec is written by hand to exercise one
detector (positive) or to look like that pattern without being it (negative).
`python tests/fixtures/make_fixtures.py` writes them to tests/fixtures/traces/*.jsonl;
a test checks the committed files match this module.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from typing import Any

MODEL = "claude-haiku-5-5"
TS = "2026-12-23T00:00:00+00:00"


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


@dataclass
class Call:
    tool: str
    args: dict[str, Any]
    result: str = ""
    chars: int | None = None  # set to fake a long result without storing it
    is_error: bool = False


@dataclass
class Turn:
    calls: list[Call] = field(default_factory=list)
    text: str = ""
    inp: int = 1000
    out: int = 100
    cache_read: int = 0


def build(
    run_id: str,
    turns: list[Turn],
    *,
    task_id: str = "fixture",
    config_id: str = "baseline",
    subtype: str = "success",
    final: str | None = None,
    grade: bool | None = None,
    max_turns: int = 10,
) -> list[dict[str, Any]]:
    lines: list[dict[str, Any]] = []

    def add(type_: str, **f: Any) -> None:
        lines.append({"v": 1, "run_id": run_id, "seq": len(lines), "ts": TS, "type": type_, **f})

    add(
        "run_start",
        task_id=task_id,
        config_id=config_id,
        model=MODEL,
        max_turns=max_turns,
        max_budget_usd=0.05,
        system_prompt_sha256=_sha("fixture"),
        tools=[],
        prompt="fixture task",
        sdk_version="fixture",
    )
    n = 0
    for i, t in enumerate(turns, 1):
        mid = f"msg_{i:02d}"
        usage = {
            "input_tokens": t.inp,
            "output_tokens": t.out,
            "cache_read_input_tokens": t.cache_read,
            "cache_creation_input_tokens": 0,
        }
        add(
            "assistant",
            message_id=mid,
            model=MODEL,
            stop_reason="tool_use" if t.calls else "end_turn",
            usage=usage,
            text=t.text,
            thinking_blocks=0,
        )
        ids = []
        for c in t.calls:
            n += 1
            tid = f"tu_{n:03d}"
            ids.append((tid, c))
            canon = json.dumps(c.args, sort_keys=True, separators=(",", ":"))
            add(
                "tool_call",
                message_id=mid,
                tool_use_id=tid,
                tool_name=f"mcp__repo__{c.tool}",
                args=c.args,
                args_sha256=_sha(canon),
            )
        for tid, c in ids:
            if c.chars is None:
                chars, body = len(c.result), c.result
            else:  # long result: store only a repeated 4000-char sample, keep the true size
                unit = c.result or "line\n"
                chars, body = c.chars, unit * (4000 // len(unit) + 1)
            add(
                "tool_result",
                tool_use_id=tid,
                is_error=c.is_error,
                content_chars=chars,
                content=body[:4000],
                content_sha256=_sha(f"{c.result}|{chars}"),
            )
    total = {
        "input_tokens": sum(t.inp for t in turns),
        "output_tokens": sum(t.out for t in turns),
        "cache_read_input_tokens": sum(t.cache_read for t in turns),
        "cache_creation_input_tokens": 0,
    }
    cost = round(total["input_tokens"] * 0.1e-6 + total["output_tokens"] * 0.5e-6, 6)
    add(
        "result",
        subtype=subtype,
        is_error=subtype != "success",
        num_turns=len(turns),
        duration_ms=1000 * len(turns),
        duration_api_ms=900 * len(turns),
        total_cost_usd=cost,
        usage=total,
        model_usage=None,
        stop_reason="end_turn" if subtype == "success" else None,
        result=final if final is not None else (turns[-1].text if turns else ""),
        session_id=f"sess_{run_id}",
        terminal_reason="completed" if subtype == "success" else "max_turns",
    )
    if grade is not None:
        add("grade", task_id=task_id, passed=grade, grader="exact", detail="fixture")
    return lines


READ_A = Call("read_file", {"path": "src/a.py"}, "def a():\n    return 1\n")
SEARCH_A = Call("search", {"pattern": "def a"}, "src/a.py:1: def a():")


def clean() -> list[dict]:
    """Negative for every detector: distinct calls, small results, graded pass."""
    return build(
        "clean",
        [
            Turn([Call("list_files", {"path": "src"}, "src/a.py\nsrc/b.py")]),
            Turn([SEARCH_A]),
            Turn([READ_A]),
            Turn([Call("read_file", {"path": "src/b.py"}, "x" * 15_000)]),
            Turn(text="a() returns 1, defined in src/a.py line 1."),
        ],
        grade=True,
    )


def d1_repeat() -> list[dict]:
    return build(
        "d1_repeat",
        [Turn([READ_A]), Turn([SEARCH_A]), Turn([READ_A]), Turn([READ_A]), Turn(text="1")],
    )


def d1_state_change() -> list[dict]:
    """Negative D1: same call twice but the result changed in between."""
    return build(
        "d1_state_change",
        [
            Turn([Call("run_tests", {"path": "tests/test_a.py"}, "1 failed")]),
            Turn([Call("run_tests", {"path": "tests/test_a.py"}, "1 passed")]),
            Turn(text="Tests pass now."),
        ],
    )


def d2_retry() -> list[dict]:
    err = Call("read_file", {"path": "src/missing.py"}, "Error.", is_error=True)
    return build(
        "d2_retry",
        [Turn([err]), Turn([err]), Turn([err]), Turn([READ_A]), Turn(text="1")],
    )


def d2_fixed() -> list[dict]:
    """Negative D2 and D5: an error (not a validation error), then a changed call succeeds."""
    return build(
        "d2_fixed",
        [
            Turn(
                [
                    Call(
                        "read_file",
                        {"path": "a.py"},
                        "File not found: a.py. Did you mean src/a.py?",
                        is_error=True,
                    )
                ]
            ),
            Turn([READ_A]),
            Turn(text="1"),
        ],
    )


def d3_oversized() -> list[dict]:
    return build(
        "d3_oversized",
        [
            Turn([Call("list_files", {"path": "."}, "path/to/file.py\n", chars=80_000)]),
            Turn([READ_A]),
            Turn(text="1"),
        ],
    )


def d5_invalid_args() -> list[dict]:
    bad = "Input validation error: 'path' is a required property"
    return build(
        "d5_invalid_args",
        [
            Turn([Call("read_file", {"file": "src/a.py"}, bad, is_error=True)]),
            Turn([Call("read_file", {"filename": "src/a.py"}, bad, is_error=True)]),
            Turn([READ_A]),
            Turn(text="1"),
        ],
    )


def d6_loop() -> list[dict]:
    return build(
        "d6_loop",
        [Turn([SEARCH_A]), Turn([READ_A])] * 3 + [Turn(text="1")],
    )


def d6_limit() -> list[dict]:
    turns = [
        Turn([Call("search", {"pattern": f"term{i}"}, f"no match for term{i}")]) for i in range(8)
    ]
    return build("d6_limit", turns, subtype="error_max_turns", final="", max_turns=8)


def d6_exploration() -> list[dict]:
    """Negative D6: alternating search/read with different args each time."""
    turns = []
    for i in range(4):
        turns.append(Turn([Call("search", {"pattern": f"def f{i}"}, f"src/m{i}.py:3")]))
        turns.append(Turn([Call("read_file", {"path": f"src/m{i}.py"}, f"def f{i}(): ...")]))
    turns.append(Turn(text="f0..f3 live in src/m0.py..src/m3.py."))
    return build("d6_exploration", turns, grade=True)


def d9_premature() -> list[dict]:
    return build(
        "d9_premature",
        [Turn([SEARCH_A]), Turn(text="The answer is 42.")],
        grade=False,
    )


def d9_honest_fail() -> list[dict]:
    """Negative D9: graded fail, but the agent said it could not determine the answer."""
    return build(
        "d9_honest_fail",
        [Turn([SEARCH_A]), Turn(text="I could not determine the value from the repository.")],
        grade=False,
    )


def demo() -> list[dict]:
    """FIXTURE for `doctor demo`: one hand-written run showing several patterns at once.

    Replace with a real recorded trace once live runs are approved.
    """
    missing = Call("read_file", {"path": "conflict/detector.py"}, "Error: not found", is_error=True)
    tree = Call("list_files", {"path": "."}, "src/conflict/detector.py\n", chars=96_000)
    return build(
        "demo-fixture",
        [
            Turn([tree], inp=1200, out=150),
            Turn([missing], inp=25_400, out=90),
            Turn([missing], inp=25_600, out=80),
            Turn(
                [Call("read_file", {"path": "src/conflict/detector.py"}, "CONFLICT_TYPES = ...")],
                inp=25_800,
                out=90,
            ),
            Turn(
                [
                    Call(
                        "search",
                        {"query": "CONFLICT_TYPES"},
                        "Input validation error: 'pattern' is a required property",
                        is_error=True,
                    )
                ],
                inp=26_400,
                out=70,
            ),
            Turn(
                [Call("read_file", {"path": "src/conflict/detector.py"}, "CONFLICT_TYPES = ...")],
                inp=26_600,
                out=60,
            ),
            Turn(text="CONFLICT_TYPES has 5 entries.", inp=27_000, out=40),
        ],
        task_id="fixture-conflict-types",
        grade=False,
    )


ALL = {
    f.__name__: f
    for f in [
        clean,
        d1_repeat,
        d1_state_change,
        d2_retry,
        d2_fixed,
        d3_oversized,
        d5_invalid_args,
        d6_loop,
        d6_limit,
        d6_exploration,
        d9_premature,
        d9_honest_fail,
        demo,
    ]
}
