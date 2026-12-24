"""One live Haiku run that provokes a real SDK schema-validation error (reviewer item 2c).

The task asks the agent to call read_file once without the required `path` argument, so
the SDK's own input validation (not our tool code) produces the error text. The trace is
recorded and redacted like any run; D5 is then run on it unchanged, and the outcome is
printed. Budget: max_turns 3, max_budget_usd 0.01. Usage (costs money):

    uv run python scripts/d5_probe.py --live
"""

import asyncio
import os
import sys
from dataclasses import replace
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from agents.repo_qa.config import load_config  # noqa: E402
from doctor.detectors import D5_PATTERN, detect_d5  # noqa: E402
from doctor.live import (  # noqa: E402
    LEDGER_CAP_USD,
    PROJECT,
    append_ledger,
    billed_usage,
    ledger_total,
)
from doctor.normalize import load_trace  # noqa: E402
from doctor.record import record_stream, run_start_fields  # noqa: E402

PROMPT = (
    "Tool check: call the read_file tool exactly once with the arguments "
    '{"start_line": 5} and no other arguments. Then reply with the exact error text the '
    "tool returned, quoted, and stop."
)
OUT = ROOT / "runs" / "d5-probe" / "d5-probe-0.jsonl"


async def main() -> int:
    if "--live" not in sys.argv:
        print("dry run: add --live to make one Haiku call (max $0.01)")
        return 0
    from claude_agent_sdk import query
    from dotenv import load_dotenv

    ledger = ROOT / "ledger.csv"
    if ledger_total(ledger) + 0.01 > LEDGER_CAP_USD:
        print("refusing: cap", file=sys.stderr)
        return 2
    load_dotenv(ROOT / ".env")
    key = os.environ.get("ANTHROPIC_API_KEY", "")
    if not key:
        print("refusing: no key in .env", file=sys.stderr)
        return 2
    cfg = replace(load_config(), config_id="d5-probe", max_turns=3, max_budget_usd=0.01)
    start = run_start_fields(
        task_id="d5-probe",
        config_id=cfg.config_id,
        model=cfg.model,
        max_turns=cfg.max_turns,
        max_budget_usd=cfg.max_budget_usd,
        system_prompt=cfg.system_prompt,
        tools=cfg.tool_list(),
        prompt=PROMPT,
    )
    repo = ROOT.parent / "_subjects" / "ibn-llm"
    summary = None
    try:
        summary = await record_stream(
            query(prompt=PROMPT, options=cfg.options(repo, key)),
            OUT,
            run_id="d5-probe-0",
            run_start=start,
        )
    finally:
        res = (summary.result if summary else None) or {}
        u = billed_usage(res) or {}
        from datetime import UTC, datetime

        append_ledger(
            ledger,
            {
                "timestamp": datetime.now(UTC).isoformat(),
                "project": PROJECT,
                "script": "scripts/d5_probe.py",
                "provider": "anthropic",
                "model": cfg.model,
                "calls": 1,
                "input_tokens": u.get("input_tokens", 0),
                "output_tokens": u.get("output_tokens", 0),
                "cache_read_tokens": u.get("cache_read_input_tokens", 0),
                "cache_write_tokens": u.get("cache_creation_input_tokens", 0),
                "cost_usd": f"{float(res.get('total_cost_usd') or 0):.6f}",
                "cost_source": "result_message",
                "note": "d5-probe real schema validation error",
            },
        )
    tr = load_trace(OUT)
    errors = [s for s in tr.steps if s.kind == "tool_result" and s.is_error]
    for e in errors:
        print(f"real error text (turn {e.turn}): {e.result_preview!r}")
        print(f"D5_PATTERN matches: {bool(D5_PATTERN.search(e.result_preview))}")
    print(f"D5 findings: {[f.evidence for f in detect_d5(tr)]}")
    print(f"cost ${res.get('total_cost_usd')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
