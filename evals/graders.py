"""Deterministic graders for evals/tasks.jsonl. No model grader is used for these tasks.

The agent is told to end with `ANSWER: <answer>`. Graders read the text after the last
ANSWER: line (or the whole reply if there is none, which usually fails exact graders).
"""

from __future__ import annotations

import re
from typing import Any

_ANSWER = re.compile(r"^\s*\**ANSWER\**\s*:\s*(.+?)\s*$", re.IGNORECASE | re.MULTILINE)


def extract_answer(text: str) -> str:
    """The last ANSWER: line's value; without one, the last non-empty line of the reply."""
    hits = _ANSWER.findall(text or "")
    if hits:
        return hits[-1].strip()
    lines = [x for x in (text or "").splitlines() if x.strip()]
    return lines[-1].strip() if lines else ""


def _items(s: str) -> set[str]:
    parts = re.split(r"[,;/]|\band\b", s)
    return {_norm(x) for x in parts if _norm(x)}


def _norm(s: str) -> str:
    s = s.strip().strip("`'\".").strip()
    return re.sub(r"\s+", " ", s).casefold()


def grade(task: dict[str, Any], final_text: str) -> tuple[bool, str]:
    """Return (passed, detail) for one task and the agent's final reply."""
    got = extract_answer(final_text)
    kind = task["grader"]
    want = task["answer"]
    if kind == "exact":
        # whitespace-insensitive, so ">=3.12, <3.13" matches ">=3.12,<3.13"
        ok = re.sub(r"\s+", "", _norm(got)) == re.sub(r"\s+", "", _norm(want))
    elif kind == "number":
        nums = re.findall(r"-?\d[\d,]*\.?\d*", got)
        ok = any(float(n.replace(",", "")) == float(want) for n in nums[:1])
    elif kind == "contains_all":
        # the listed items exactly, in any order, with no extra items
        ok = _items(got) == {_norm(w) for w in want}
    elif kind == "regex":
        ok = re.search(want, got, re.IGNORECASE | re.DOTALL) is not None
    else:
        raise ValueError(f"unknown grader {kind!r}")
    return ok, f"grader={kind} expected={want!r} got={got[:200]!r}"
