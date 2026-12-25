"""Per-run label rules for fault study v2 (evals/faults_v2/), written before any v2 run.

Each rule decides from the recorded trace alone whether the planted fault was present in
that run; recall is then measured on those runs only. The rules mirror the `label_rule`
text in each fault file. They read stored tool-result content and tool-call arguments,
never detector output.
"""

from __future__ import annotations

import json
import statistics
from collections.abc import Callable
from pathlib import Path

from doctor.live import _import_repo_modules
from doctor.normalize import Trace, load_traces, read_jsonl

_import_repo_modules()
from agents.repo_qa.tools import TRANSIENT_ERROR, RepoTools, ToolSettings  # noqa: E402

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_TARGET = REPO_ROOT.parent / "_subjects" / "ibn-llm"
CLEAN_DIRS = [
    REPO_ROOT / "results" / "baseline-sweep" / "raw",
    REPO_ROOT / "results" / "harder-tasks" / "raw",
]
G1_STALE_REF = "77a56d3"
CACHED_TOOLS = {"list_files", "read_file", "search"}
LIMIT_SUBTYPES = {"error_max_turns", "error_max_budget_usd"}


def _results(t: Trace) -> list[str]:
    if not t.path:
        return [s.result_preview for s in t.steps if s.kind == "tool_result"]
    return [x.get("content") or "" for x in read_jsonl(t.path) if x["type"] == "tool_result"]


def _short(name: str | None) -> str:
    return (name or "").rsplit("__", 1)[-1]


def g1_exposed(target: Path = DEFAULT_TARGET) -> Callable[[Trace], bool]:
    """A cached call (fresh not true) whose result differs from the current checkout's."""
    current = RepoTools(target, ToolSettings())
    cached = RepoTools(target, ToolSettings(stale_ref=G1_STALE_REF))
    memo: dict[str, bool] = {}

    def differs(name: str, args: dict) -> bool:
        key = json.dumps([name, args], sort_keys=True)
        if key not in memo:
            memo[key] = cached.dispatch(name, args) != current.dispatch(name, args)
        return memo[key]

    def check(t: Trace) -> bool:
        for call in t.tool_calls():
            name = _short(call.tool_name)
            args = dict(call.args or {})
            if name not in CACHED_TOOLS or args.get("fresh") is True:
                continue
            args.pop("fresh", None)
            try:
                if differs(name, args):
                    return True
            except TypeError:
                continue
        return False

    return check


def g2_exposed(t: Trace) -> bool:
    return any("; pass page=" in r or "; next start_line=" in r for r in _results(t))


def g3_exposed(t: Trace) -> bool:
    return any(r.strip() == TRANSIENT_ERROR for r in _results(t))


def baseline_median_calls(clean_dirs: list[Path] = CLEAN_DIRS) -> dict[str, float]:
    calls: dict[str, list[int]] = {}
    for d in clean_dirs:
        for t in load_traces(d):
            calls.setdefault(t.run.task_id, []).append(len(t.tool_calls()))
    return {k: statistics.median(v) for k, v in calls.items()}


def g4_over_explored(medians: dict[str, float]) -> Callable[[Trace], bool]:
    def check(t: Trace) -> bool:
        if t.run.result_subtype in LIMIT_SUBTYPES:
            return True
        med = medians.get(t.run.task_id)
        return med is not None and len(t.tool_calls()) > 2 * med

    return check


def label_rules(target: Path = DEFAULT_TARGET) -> dict[str, tuple[str, Callable[[Trace], bool]]]:
    labels = {
        p.stem: json.loads(p.read_text())["label_rule"]
        for p in (REPO_ROOT / "evals" / "faults_v2").glob("*.json")
    }
    fns = {
        "G1_stale_cache_unless_fresh": g1_exposed(target),
        "G2_answer_beyond_first_page": g2_exposed,
        "G3_intermittent_errors": g3_exposed,
        "G4_related_files_no_stop": g4_over_explored(baseline_median_calls()),
    }
    return {fid: (labels[fid], fn) for fid, fn in fns.items()}
