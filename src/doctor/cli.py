"""Command line entry point."""

from __future__ import annotations

import argparse
import tempfile
from pathlib import Path

DESCRIPTION = (
    "Point it at your agent's runs. It tells you what "
    "is going wrong, what to change, and whether the change worked."
)

REPO_ROOT = Path(__file__).resolve().parents[2]
DEMO_TRACE = REPO_ROOT / "tests" / "fixtures" / "traces" / "demo.jsonl"


def _summary(payload: dict, out: Path) -> None:
    findings = payload["findings"]
    print(f"Runs: {len(payload['runs'])}  Findings: {len(findings)}")
    for i, f in enumerate(findings, 1):
        turns = ",".join(str(t) for t in f["turns"])
        print(
            f"{i:>2}. {f['detector']} {f['severity']:<6} ~{f['estimated_wasted_tokens']:>7,} tok"
            f"  turns {turns:<10} {f['title']}"
        )
    print(f"Wrote {out / 'report.md'} and {out / 'findings.json'}")


def cmd_analyse(args: argparse.Namespace) -> int:
    from doctor.report import analyse

    src = Path(args.run_dir)
    out = Path(args.out) if args.out else (src if src.is_dir() else src.parent)
    payload = analyse(src, out)
    _summary(payload, out)
    return 0


def cmd_demo(args: argparse.Namespace) -> int:
    from doctor.report import FIXTURE_LABEL, analyse

    out = Path(args.out) if args.out else Path(tempfile.mkdtemp(prefix="doctor-demo-"))
    print(FIXTURE_LABEL)
    payload = analyse(DEMO_TRACE, out, fixture=True, source="tests/fixtures/traces/demo.jsonl")
    _summary(payload, out)
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="doctor", description=DESCRIPTION)
    sub = parser.add_subparsers(dest="command")

    p = sub.add_parser("analyse", help="Analyse a trace file or a directory of traces.")
    p.add_argument("run_dir", help="A .jsonl trace or a directory of them (for example runs/x).")
    p.add_argument("--out", help="Output directory (default: the run directory).")
    p.set_defaults(func=cmd_analyse)

    p = sub.add_parser("demo", help="Analyse the bundled FIXTURE trace offline (no API key).")
    p.add_argument("--out", help="Output directory (default: a new temp directory).")
    p.set_defaults(func=cmd_demo)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if not getattr(args, "func", None):
        parser.print_help()
        return 0
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
