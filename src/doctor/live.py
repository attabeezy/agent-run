"""`doctor record`: run an agent over a task file and record traces.

Without --live this is a dry run: it prints the plan and an upper bound on spend and makes
no API call. With --live it loads .env (only here, never at import time), checks the
ledger cap, runs each task through claude_agent_sdk.query(), records the trace, grades it
and appends one ledger row for the batch, even if the batch fails part way.

Tests exercise the live path with an injected fake `query_fn`; no real query() is started.
"""

from __future__ import annotations

import csv
import json
import os
import sys
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from doctor.record import record_stream, run_start_fields, write_grade

REPO_ROOT = Path(__file__).resolve().parents[2]
PROJECT = "agent-run"
LEDGER_CAP_USD = 9.0
LEDGER_HEADER = [
    "timestamp",
    "project",
    "script",
    "provider",
    "model",
    "calls",
    "input_tokens",
    "output_tokens",
    "cache_read_tokens",
    "cache_write_tokens",
    "cost_usd",
    "cost_source",
    "note",
]


def _import_repo_modules() -> None:
    """agents/ and evals/ live in the repository, not in the installed package."""
    if str(REPO_ROOT) not in sys.path:
        sys.path.insert(0, str(REPO_ROOT))


SPLITS = ("dev", "held_out", "all")


def load_tasks(path: str | Path, *, split: str = "dev") -> list[dict[str, Any]]:
    """dev: non-held-out tasks (default). held_out: only the held-out tasks (final runs).
    all: every task (never labelled held-out in results)."""
    if split not in SPLITS:
        raise ValueError(f"split must be one of {SPLITS}")
    tasks = [json.loads(x) for x in Path(path).read_text(encoding="utf-8").splitlines() if x]
    if split == "dev":
        return [t for t in tasks if not t.get("held_out")]
    if split == "held_out":
        return [t for t in tasks if t.get("held_out")]
    return tasks


def ledger_total(path: Path, provider: str = "anthropic") -> float:
    if not path.exists():
        return 0.0
    with path.open(newline="") as fh:
        return sum(
            float(r["cost_usd"] or 0) for r in csv.DictReader(fh) if r["provider"] == provider
        )


def append_ledger(path: Path, row: dict[str, Any]) -> None:
    new = not path.exists() or path.stat().st_size == 0
    with path.open("a", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=LEDGER_HEADER, lineterminator="\n")
        if new:
            w.writeheader()
        w.writerow({k: row.get(k, "") for k in LEDGER_HEADER})


MODEL_USAGE_KEYS = {
    "input_tokens": "inputTokens",
    "output_tokens": "outputTokens",
    "cache_read_input_tokens": "cacheReadInputTokens",
    "cache_creation_input_tokens": "cacheCreationInputTokens",
}


def billed_usage(result: dict[str, Any]) -> dict[str, int] | None:
    """Token totals summed over ResultMessage.model_usage (all models).

    Measured 2026-12-23: model_usage (and total_cost_usd) include about 1,240 uncached input
    tokens per run that ResultMessage.usage does not, so the ledger uses model_usage.
    """
    mu = result.get("model_usage")
    if not mu:
        return None
    return {k: sum(int(m.get(v) or 0) for m in mu.values()) for k, v in MODEL_USAGE_KEYS.items()}


class SweepStopped(RuntimeError):
    """Raised by SpendGuard to stop a sweep; the ledger row is still written."""


@dataclass
class SpendGuard:
    """Spend limits checked around every run of a sweep.

    stop_total_usd: hard stop on ledger total. A run starts only if ledger_start + spent +
    that run's max_budget_usd stays at or under it, so the limit cannot be passed.
    abort_after_runs / abort_mean_usd: after the first N runs, stop if their mean cost is
    above the limit (for example 3x the baseline mean).
    """

    ledger_start: float = 0.0
    stop_total_usd: float | None = None
    abort_after_runs: int | None = None
    abort_mean_usd: float | None = None
    spent: float = 0.0
    costs: list[float] = field(default_factory=list)
    harness_errors: int = 0
    planned_runs: int | None = None

    def before_run(self, max_budget_usd: float) -> None:
        if self.stop_total_usd is not None and (
            self.ledger_start + self.spent + max_budget_usd > self.stop_total_usd + 1e-12
        ):
            raise SweepStopped(
                f"hard stop: ledger ${self.ledger_start + self.spent:.6f} + next run budget "
                f"${max_budget_usd} would pass ${self.stop_total_usd}"
            )

    def after_run(self, cost: float) -> None:
        self.spent += cost
        self.costs.append(cost)
        n = self.abort_after_runs
        if n and self.abort_mean_usd is not None and len(self.costs) == n:
            mean = sum(self.costs) / n
            if mean > self.abort_mean_usd:
                raise SweepStopped(
                    f"abort: first {n} runs averaged ${mean:.6f} > ${self.abort_mean_usd:.6f}"
                )
        if n and self.planned_runs and self.stop_total_usd is not None and len(self.costs) == n:
            mean = sum(self.costs) / n
            projected = self.ledger_start + self.spent + mean * (self.planned_runs - n)
            print(
                f"projection after {n} runs: ledger ${projected:.4f} at sweep end "
                f"(stop ${self.stop_total_usd})",
                file=sys.stderr,
            )
            if projected > self.stop_total_usd:
                raise SweepStopped(
                    f"abort: projected ledger ${projected:.4f} > stop ${self.stop_total_usd}"
                )


@dataclass
class Plan:
    agent: str
    config_id: str
    model: str
    tasks: list[dict[str, Any]]
    reps: int
    max_budget_usd: float

    @property
    def runs(self) -> int:
        return len(self.tasks) * self.reps

    @property
    def max_spend(self) -> float:
        return self.runs * self.max_budget_usd


def make_plan(
    agent: str,
    tasks_path: str,
    config_id: str,
    reps: int,
    limit: int | None,
    split: str,
    model: str | None = None,
    max_budget_usd: float | None = None,
    task_ids: list[str] | None = None,
) -> tuple[Plan, Any]:
    if agent != "repo_qa":
        raise ValueError(f"unknown agent {agent!r}; available: repo_qa")
    _import_repo_modules()
    from agents.repo_qa.config import load_config

    cfg = load_config(config_id, model=model)
    if max_budget_usd is not None:
        if not 0 < max_budget_usd <= 1:
            raise ValueError("max_budget_usd must be in (0, 1]")
        cfg.max_budget_usd = max_budget_usd
    tasks = load_tasks(tasks_path, split=split)
    if task_ids:
        unknown = set(task_ids) - {t["id"] for t in tasks}
        if unknown:
            raise ValueError(f"task ids not in split: {sorted(unknown)}")
        tasks = [t for t in tasks if t["id"] in set(task_ids)]
    if limit:
        tasks = tasks[:limit]
    return Plan(agent, cfg.config_id, cfg.model, tasks, reps, cfg.max_budget_usd), cfg


async def record_tasks(
    plan: Plan,
    cfg: Any,
    *,
    repo: Path,
    out_dir: Path,
    api_key: str,
    ledger: Path,
    query_fn: Callable[..., Any],
    sweep_id: str,
    guard: SpendGuard | None = None,
) -> list[dict[str, Any]]:
    """Run every task x rep, record and grade each run, then write one ledger row."""
    _import_repo_modules()
    from evals.graders import grade

    rows: list[dict[str, Any]] = []
    totals = {
        "input_tokens": 0,
        "output_tokens": 0,
        "cache_read_input_tokens": 0,
        "cache_creation_input_tokens": 0,
    }
    cost = 0.0
    calls = 0
    try:
        for task in plan.tasks:
            for rep in range(plan.reps):
                run_id = f"{task['id']}-{cfg.config_id}-{rep}"
                start = run_start_fields(
                    task_id=task["id"],
                    config_id=cfg.config_id,
                    model=cfg.model,
                    max_turns=cfg.max_turns,
                    max_budget_usd=cfg.max_budget_usd,
                    system_prompt=cfg.system_prompt,
                    tools=cfg.tool_list(),
                    prompt=task["question"],
                )
                if guard:
                    guard.before_run(cfg.max_budget_usd)
                options = cfg.options(repo, api_key)
                calls += 1
                try:
                    summary = await record_stream(
                        query_fn(prompt=task["question"], options=options),
                        out_dir / f"{run_id}.jsonl",
                        run_id=run_id,
                        run_start=start,
                    )
                except Exception as exc:  # recorded in the trace; keep the sweep going
                    print(f"{run_id}: harness error {type(exc).__name__}", file=sys.stderr)
                    rows.append(
                        {
                            "run_id": run_id,
                            "passed": False,
                            "cost_usd": None,
                            "num_turns": None,
                            "subtype": "harness_error",
                        }
                    )
                    if guard:
                        guard.harness_errors += 1
                        if guard.harness_errors >= 3:
                            raise SweepStopped("abort: 3 harness errors") from exc
                    continue
                res = summary.result or {}
                usage = billed_usage(res) or res.get("usage") or summary.usage_from_messages
                for k in totals:
                    totals[k] += int(usage.get(k) or 0)
                run_cost = float(res.get("total_cost_usd") or 0.0)
                cost += run_cost
                passed, detail = grade(task, res.get("result") or "")
                write_grade(
                    summary.path,
                    task_id=task["id"],
                    passed=passed,
                    grader=task["grader"],
                    detail=detail,
                )
                rows.append(
                    {
                        "run_id": run_id,
                        "passed": passed,
                        "cost_usd": res.get("total_cost_usd"),
                        "num_turns": res.get("num_turns"),
                        "subtype": res.get("subtype"),
                    }
                )
                if guard:
                    guard.after_run(run_cost)
    finally:
        append_ledger(
            ledger,
            {
                "timestamp": datetime.now(UTC).isoformat(),
                "project": PROJECT,
                "script": "doctor record",
                "provider": "anthropic",
                "model": cfg.model,
                "calls": calls,
                "input_tokens": totals["input_tokens"],
                "output_tokens": totals["output_tokens"],
                "cache_read_tokens": totals["cache_read_input_tokens"],
                "cache_write_tokens": totals["cache_creation_input_tokens"],
                "cost_usd": f"{cost:.6f}",
                "cost_source": "result_message",
                "note": f"{sweep_id} {cfg.config_id}".replace(",", " "),
            },
        )
    return rows


def record_command(
    agent: str,
    tasks_path: str,
    *,
    live: bool,
    repo: str,
    config_id: str = "baseline",
    reps: int = 1,
    limit: int | None = None,
    split: str = "dev",
    out: str | None = None,
    ledger: Path | None = None,
    query_fn: Callable[..., Any] | None = None,
    env_file: Path | None = None,
    model: str | None = None,
    max_budget_usd: float | None = None,
    task_ids: list[str] | None = None,
    guard: SpendGuard | None = None,
) -> int:
    import asyncio

    plan, cfg = make_plan(
        agent,
        tasks_path,
        config_id,
        reps,
        limit,
        split,
        model=model,
        max_budget_usd=max_budget_usd,
        task_ids=task_ids,
    )
    ledger = ledger or REPO_ROOT / "ledger.csv"
    spent = ledger_total(ledger)
    print(f"agent={plan.agent} config={plan.config_id} model={plan.model}")
    print(f"tasks={len(plan.tasks)} reps={plan.reps} runs={plan.runs} (task split {split})")
    print(
        f"upper bound on spend: {plan.runs} x max_budget_usd {plan.max_budget_usd} = "
        f"${plan.max_spend:.2f}; ledger so far ${spent:.6f} of ${LEDGER_CAP_USD:.2f}"
    )
    if not live:
        print("dry run: no API calls made. Add --live to run (costs money).")
        return 0

    if spent >= LEDGER_CAP_USD:
        print("refusing: ledger total is at or above the project cap", file=sys.stderr)
        return 2
    if spent + plan.max_spend > LEDGER_CAP_USD:
        print("refusing: the worst case would exceed the project cap", file=sys.stderr)
        return 2
    from dotenv import load_dotenv

    load_dotenv(env_file or REPO_ROOT / ".env")
    api_key = os.environ.get("ANTHROPIC_API_KEY", "")
    if not api_key:
        print("refusing: ANTHROPIC_API_KEY not set in .env", file=sys.stderr)
        return 2
    if query_fn is None:
        from claude_agent_sdk import query as query_fn  # real API calls from here on
    repo_path = Path(repo).resolve()
    sweep_id = out and Path(out).name or datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    out_dir = Path(out) if out else REPO_ROOT / "runs" / sweep_id
    out_dir.mkdir(parents=True, exist_ok=True)
    try:
        rows = asyncio.run(
            record_tasks(
                plan,
                cfg,
                repo=repo_path,
                out_dir=out_dir,
                api_key=api_key,
                ledger=ledger,
                query_fn=query_fn,
                sweep_id=sweep_id,
                guard=guard,
            )
        )
    except SweepStopped as exc:
        print(f"stopped: {exc}", file=sys.stderr)
        return 3
    passed = sum(1 for r in rows if r["passed"])
    print(f"recorded {len(rows)} runs to {out_dir}; graded pass {passed} of {len(rows)}")
    return 0


def eval_command(
    agent: str,
    tasks_path: str,
    configs: list[str],
    *,
    study: str,
    live: bool,
    repo: str,
    reps: int = 3,
    limit: int | None = None,
    split: str = "dev",
    model: str | None = None,
    ledger: Path | None = None,
    query_fn: Callable[..., Any] | None = None,
    env_file: Path | None = None,
    runs_root: Path | None = None,
    results_root: Path | None = None,
    max_budget_usd: float | None = None,
    task_ids: list[str] | None = None,
    stop_total_usd: float | None = None,
    abort_after_runs: int | None = None,
    abort_mean_usd: float | None = None,
) -> int:
    """Eval runner: record every config over the task suite, then write one study per config.

    The combined worst case (sum over configs of runs x max_budget_usd) is checked against
    the cap before the first run, so a sweep is not left half done by the guard.
    """
    plans = [
        make_plan(
            agent,
            tasks_path,
            c,
            reps,
            limit,
            split,
            model=model,
            max_budget_usd=max_budget_usd,
            task_ids=task_ids,
        )[0]
        for c in configs
    ]
    ledger = ledger or REPO_ROOT / "ledger.csv"
    worst = sum(p.max_spend for p in plans)
    spent = ledger_total(ledger)
    print(
        f"eval study={study} configs={','.join(configs)} runs={sum(p.runs for p in plans)} "
        f"worst case ${worst:.2f}; ledger ${spent:.6f} of ${LEDGER_CAP_USD:.2f}"
    )
    if not live:
        for p in plans:
            print(f"  {p.config_id}: {p.runs} runs, model {p.model}, worst ${p.max_spend:.2f}")
        print("dry run: no API calls made. Add --live to run (costs money).")
        return 0
    if spent + worst > LEDGER_CAP_USD:
        print("refusing: the sweep's worst case would exceed the project cap", file=sys.stderr)
        return 2
    from doctor.results import write_study

    runs_root = runs_root or REPO_ROOT / "runs"
    guard = SpendGuard(
        ledger_start=spent,
        stop_total_usd=stop_total_usd,
        abort_after_runs=abort_after_runs,
        abort_mean_usd=abort_mean_usd,
        planned_runs=sum(p.runs for p in plans),
    )
    for c in configs:
        out = runs_root / study / c
        rc = record_command(
            agent,
            tasks_path,
            live=True,
            repo=repo,
            config_id=c,
            reps=reps,
            limit=limit,
            split=split,
            out=str(out),
            ledger=ledger,
            query_fn=query_fn,
            env_file=env_file,
            model=model,
            max_budget_usd=max_budget_usd,
            task_ids=task_ids,
            guard=guard,
        )
        if any(out.glob("*.jsonl")):
            write_study(out, study, c, held_out=split == "held_out", out_root=results_root)
        if rc != 0:
            print(f"sweep stopped in {c}; spent ${guard.spent:.6f}", file=sys.stderr)
            return rc
    print(f"sweep done; spent ${guard.spent:.6f}")
    return 0
