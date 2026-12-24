"""Command line entry point."""

from __future__ import annotations

import argparse
import sys
import tempfile
from pathlib import Path

DESCRIPTION = (
    "Point it at your agent's runs. It tells you what "
    "is going wrong, what to change, and whether the change worked."
)

REPO_ROOT = Path(__file__).resolve().parents[2]
DEMO_FIXTURE = "tests/fixtures/traces/demo.jsonl"
DEMO_RECORDED = "results/probe-5/raw/t05-baseline-0.jsonl"
RECORDED_LABEL = (
    "RECORDED: a real repo_qa run on claude-haiku-5-5 (2026-12-23, task t05, redacted), "
    "from results/probe-5/. Use --fixture for a hand-written trace that shows findings."
)


def _summary(payload: dict, out: Path) -> None:
    findings = payload["findings"]
    print(f"Runs: {len(payload['runs'])}  Findings: {len(findings)}")
    for i, f in enumerate(findings, 1):
        turns = ",".join(str(t) for t in f["turns"])
        size = "failed run" if f["detector"] == "D9" else f"~{f['estimated_wasted_tokens']:,} tok"
        print(
            f"{i:>2}. {f['detector']} {f['severity']:<6} {size:>12}  turns {turns:<10} {f['title']}"
        )
    print(f"Wrote {out / 'report.md'} and {out / 'findings.json'}")


def default_out(src: Path, suffix: str = "") -> Path:
    """Outputs go to doctor-out/<input name>, never into the input (which may be results/)."""
    name = src.stem if src.suffix == ".jsonl" else src.name
    return Path("doctor-out") / (f"{name}-{suffix}" if suffix else name)


def cmd_analyse(args: argparse.Namespace) -> int:
    from doctor.report import analyse

    src = Path(args.run_dir)
    out = Path(args.out) if args.out else default_out(src)
    payload = analyse(src, out)
    _summary(payload, out)
    return 0


def cmd_demo(args: argparse.Namespace) -> int:
    from doctor.report import FIXTURE_LABEL, analyse

    out = Path(args.out) if args.out else Path(tempfile.mkdtemp(prefix="doctor-demo-"))
    rel = DEMO_FIXTURE if args.fixture else DEMO_RECORDED
    print(FIXTURE_LABEL if args.fixture else RECORDED_LABEL)
    payload = analyse(REPO_ROOT / rel, out, fixture=args.fixture, source=rel)
    _summary(payload, out)
    return 0


DEFAULT_TARGET = REPO_ROOT.parent / "_subjects" / "ibn-llm"


def cmd_record(args: argparse.Namespace) -> int:
    from doctor.live import record_command

    return record_command(
        args.agent,
        args.tasks,
        live=args.live,
        repo=args.repo,
        config_id=args.config,
        reps=args.reps,
        limit=args.limit,
        split=args.split.replace("-", "_"),
        out=args.out,
        model=args.model,
        max_budget_usd=args.max_budget_usd,
        task_ids=args.task_ids.split(",") if args.task_ids else None,
    )


def cmd_eval(args: argparse.Namespace) -> int:
    from doctor.live import eval_command

    return eval_command(
        args.agent,
        args.tasks,
        [c.strip() for c in args.configs.split(",") if c.strip()],
        study=args.study,
        live=args.live,
        repo=args.repo,
        reps=args.reps,
        limit=args.limit,
        split=args.split.replace("-", "_"),
        model=args.model,
        max_budget_usd=args.max_budget_usd,
        task_ids=args.task_ids.split(",") if args.task_ids else None,
        stop_total_usd=args.stop_at_usd,
        abort_after_runs=args.abort_after_runs,
        abort_mean_usd=args.abort_mean_usd,
    )


def cmd_compare(args: argparse.Namespace) -> int:
    from doctor.compare import compare

    out = Path(args.out) if args.out else default_out(Path(args.revised), "compare")
    payload = compare(args.baseline, args.revised, out)
    a, b = payload["a"], payload["b"]
    print(f"{payload['label_a']}: pass {a['passes']} of {a['graded']}, ${a['cost_total_usd']:.6f}")
    print(f"{payload['label_b']}: pass {b['passes']} of {b['graded']}, ${b['cost_total_usd']:.6f}")
    print(f"Wrote {out / 'compare.md'} and {out / 'compare.json'}")
    return 0


def cmd_score_faults(args: argparse.Namespace) -> int:
    from doctor.faultscore import write_scores
    from doctor.results import git_commit

    payload = write_scores(
        Path(args.faults_root),
        [Path(c) for c in args.clean.split(",")],
        Path(args.labels),
        Path(args.out),
        git_commit=git_commit(),
        name=args.name,
        note=args.note,
    )
    s = payload["summary"]
    print(
        f"recall {s['recall_runs']}; faults detected {s['faults_detected']}; "
        f"precision {s['precision']} (lenient {s['precision_lenient']}); "
        f"false alarms per clean run {payload['clean']['false_alarms_per_clean_run']}"
    )
    print(f"Wrote {args.out}")
    return 0


def cmd_review(args: argparse.Namespace) -> int:
    from doctor.review import review_command

    return review_command(
        args.run_dir,
        live=args.live,
        out=args.out,
        limit=args.limit,
        detectors=args.detectors.split(",") if args.detectors else None,
    )


def cmd_estimate(args: argparse.Namespace) -> int:
    from doctor.estimate import Assumptions, estimate, render
    from doctor.live import _import_repo_modules

    _import_repo_modules()
    from agents.repo_qa.config import load_config
    from agents.repo_qa.tools import tool_specs

    cfg = load_config(args.config)
    est = estimate(cfg.system_prompt, tool_specs(cfg.tool_settings), Assumptions(turns=args.turns))
    print(render(est, f"{args.agent} ({cfg.config_id})"))
    return 0


def cmd_results(args: argparse.Namespace) -> int:
    from doctor.results import write_study

    payload = write_study(args.run_dir, args.study, args.name, held_out=args.held_out)
    s = payload["summary"]
    print(
        f"{payload['study']}/{payload['name']}: {s['pass']} passed, "
        f"${s['cost_total_usd']:.6f} total, turns median {s['turns_median']}"
    )
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="doctor", description=DESCRIPTION)
    sub = parser.add_subparsers(dest="command")

    p = sub.add_parser("analyse", help="Analyse a trace file or a directory of traces.")
    p.add_argument("run_dir", help="A .jsonl trace or a directory of them (for example runs/x).")
    p.add_argument("--out", help="Output directory (default: doctor-out/<name>).")
    p.set_defaults(func=cmd_analyse)

    p = sub.add_parser("demo", help="Analyse a bundled recorded trace offline (no API key).")
    p.add_argument("--out", help="Output directory (default: a new temp directory).")
    p.add_argument("--fixture", action="store_true", help="Use the hand-written FIXTURE trace.")
    p.set_defaults(func=cmd_demo)

    p = sub.add_parser("record", help="Run an agent over tasks and record traces (dry run).")
    p.add_argument("--agent", required=True, choices=["repo_qa"])
    p.add_argument("--tasks", required=True, help="Task file, for example evals/tasks.jsonl.")
    p.add_argument("--repo", default=str(DEFAULT_TARGET), help="Target repository checkout.")
    p.add_argument("--config", default="baseline", help="baseline or a fault id in evals/faults.")
    p.add_argument("--reps", type=int, default=1)
    p.add_argument(
        "--model",
        choices=["claude-haiku-5-5", "claude-sonnet-5-5"],
        help="Default claude-haiku-5-5; sets the per-run budget for the model.",
    )
    p.add_argument("--limit", type=int, help="Only the first N tasks.")
    p.add_argument(
        "--split",
        choices=["dev", "held-out", "all"],
        default="dev",
        help="dev (default), held-out (final runs only), or all.",
    )
    p.add_argument("--out", help="Output directory (default: runs/<timestamp>).")
    p.add_argument("--max-budget-usd", type=float, help="Override the per-run budget.")
    p.add_argument("--task-ids", help="Comma list of task ids within the split.")
    p.add_argument("--live", action="store_true", help="Make real API calls (costs money).")
    p.set_defaults(func=cmd_record)

    p = sub.add_parser("eval", help="Eval runner: record configs over the task suite (dry run).")
    p.add_argument("--agent", default="repo_qa", choices=["repo_qa"])
    p.add_argument("--tasks", default="evals/tasks.jsonl")
    p.add_argument("--configs", default="baseline", help="Comma list: baseline,F2_...")
    p.add_argument("--study", required=True)
    p.add_argument("--repo", default=str(DEFAULT_TARGET))
    p.add_argument("--reps", type=int, default=3)
    p.add_argument("--limit", type=int)
    p.add_argument(
        "--split",
        choices=["dev", "held-out", "all"],
        default="dev",
        help="dev (default), held-out (final runs only), or all.",
    )
    p.add_argument("--model", choices=["claude-haiku-5-5", "claude-sonnet-5-5"])
    p.add_argument("--max-budget-usd", type=float, help="Override the per-run budget.")
    p.add_argument("--task-ids", help="Comma list of task ids within the split.")
    p.add_argument("--live", action="store_true", help="Make real API calls (costs money).")
    p.add_argument("--stop-at-usd", type=float, help="Hard stop on the ledger total.")
    p.add_argument("--abort-after-runs", type=int, help="Check mean cost after N runs...")
    p.add_argument("--abort-mean-usd", type=float, help="...and stop if it is above this.")
    p.set_defaults(func=cmd_eval)

    p = sub.add_parser("compare", help="Compare baseline and revised run directories.")
    p.add_argument("baseline")
    p.add_argument("revised")
    p.add_argument("--out", help="Output directory (default: doctor-out/<revised>-compare).")
    p.set_defaults(func=cmd_compare)

    p = sub.add_parser("score-faults", help="Precision and recall against planted faults.")
    p.add_argument("--faults-root", default="runs/fault-study")
    p.add_argument(
        "--clean", default="runs/baseline-sweep/baseline", help="Comma list of clean run dirs."
    )
    p.add_argument("--labels", default="evals/faults")
    p.add_argument("--out", default="results/fault-study")
    p.add_argument("--name", default="fault-study")
    p.add_argument("--note", default="", help="One line shown under the title.")
    p.set_defaults(func=cmd_score_faults)

    p = sub.add_parser("review", help="Model review of flagged spans only (dry run).")
    p.add_argument("run_dir")
    p.add_argument("--out", help="Output directory (default: doctor-out/<name>-review).")
    p.add_argument("--limit", type=int, help="Review only the top N findings.")
    p.add_argument("--detectors", help="Comma list: review only these detectors' findings.")
    p.add_argument("--live", action="store_true", help="Make real API calls (costs money).")
    p.set_defaults(func=cmd_review)

    p = sub.add_parser("results", help="Write a results/ study file from recorded traces.")
    p.add_argument("run_dir")
    p.add_argument("--study", required=True)
    p.add_argument("--name", required=True)
    p.add_argument("--held-out", action="store_true")
    p.set_defaults(func=cmd_results)

    p = sub.add_parser("estimate", help="Offline per-run cost estimate from prompt and tools.")
    p.add_argument("--agent", default="repo_qa", choices=["repo_qa"])
    p.add_argument("--config", default="baseline")
    p.add_argument("--turns", type=int, default=10)
    p.set_defaults(func=cmd_estimate)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if not getattr(args, "func", None):
        parser.print_help()
        return 0
    try:
        return args.func(args)
    except FileNotFoundError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
