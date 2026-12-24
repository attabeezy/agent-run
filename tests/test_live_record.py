"""The live record path, exercised only with a fake query function (no API call)."""

import csv
import json
from pathlib import Path

from fixtures import sdk_stream

from doctor.cli import main
from doctor.live import record_command

ROOT = Path(__file__).resolve().parents[1]
TASKS = str(ROOT / "evals" / "tasks.jsonl")


def fake_query(*, prompt, options):
    assert options.max_turns and options.max_budget_usd
    assert options.env["ANTHROPIC_API_KEY"] == "test-not-a-key"
    return sdk_stream.stream()


def test_dry_run_makes_no_calls(tmp_path, capsys):
    rc = main(["record", "--agent", "repo_qa", "--tasks", TASKS, "--repo", str(tmp_path)])
    assert rc == 0
    out = capsys.readouterr().out
    assert "dry run" in out and "tasks=18" in out


def test_live_path_with_fake_query(tmp_path, monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-not-a-key")
    ledger = tmp_path / "ledger.csv"
    out = tmp_path / "sweep"
    rc = record_command(
        "repo_qa",
        TASKS,
        live=True,
        repo=str(tmp_path),
        limit=2,
        out=str(out),
        ledger=ledger,
        query_fn=fake_query,
        env_file=tmp_path / "missing.env",
    )
    assert rc == 0
    files = sorted(out.glob("*.jsonl"))
    assert [f.name for f in files] == ["t01-baseline-0.jsonl", "t03-baseline-0.jsonl"]
    last = json.loads(files[0].read_text().splitlines()[-1])
    assert last["type"] == "grade" and last["passed"] is False  # fixture answers "1"
    rows = list(csv.DictReader(ledger.open()))
    assert len(rows) == 1
    assert rows[0]["calls"] == "2" and rows[0]["cost_source"] == "result_message"
    assert float(rows[0]["cost_usd"]) == 2 * 0.000731
    assert int(rows[0]["input_tokens"]) == 2 * sdk_stream.TOTAL["input_tokens"]


def test_live_refuses_without_key(tmp_path, monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    rc = record_command(
        "repo_qa",
        TASKS,
        live=True,
        repo=str(tmp_path),
        ledger=tmp_path / "ledger.csv",
        query_fn=fake_query,
        env_file=tmp_path / "missing.env",
    )
    assert rc == 2


def test_live_refuses_over_cap(tmp_path, monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-not-a-key")
    ledger = tmp_path / "ledger.csv"
    ledger.write_text(
        "timestamp,project,script,provider,model,calls,input_tokens,output_tokens,"
        "cache_read_tokens,cache_write_tokens,cost_usd,cost_source,note\n"
        "t,agent-run,x,anthropic,m,1,0,0,0,0,8.990000,result_message,prior\n"
    )
    rc = record_command(
        "repo_qa", TASKS, live=True, repo=str(tmp_path), ledger=ledger, query_fn=fake_query
    )
    assert rc == 2


def test_dry_run_sonnet_budget(tmp_path, capsys):
    rc = main(
        [
            "record",
            "--agent",
            "repo_qa",
            "--tasks",
            TASKS,
            "--repo",
            str(tmp_path),
            "--model",
            "claude-sonnet-5-5",
            "--limit",
            "5",
        ]
    )
    assert rc == 0
    out = capsys.readouterr().out
    assert "model=claude-sonnet-5-5" in out and "5 x max_budget_usd 0.1 = $0.50" in out


def test_task_splits():
    from doctor.live import load_tasks

    dev = load_tasks(TASKS)
    held = load_tasks(TASKS, split="held_out")
    assert len(dev) == 18 and not any(t["held_out"] for t in dev)
    assert [t["id"] for t in held] == ["t02", "t06", "t12", "t14", "t17"]
    assert len(load_tasks(TASKS, split="all")) == 23


def test_held_out_eval_runs_only_held_out_and_labels_study(tmp_path, monkeypatch):
    from doctor.live import eval_command

    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-not-a-key")
    seen = []

    def q(*, prompt, options):
        seen.append(prompt)
        return sdk_stream.stream()

    rc = eval_command(
        "repo_qa",
        TASKS,
        ["baseline"],
        study="final",
        live=True,
        repo=str(tmp_path),
        reps=1,
        split="held_out",
        ledger=tmp_path / "l.csv",
        query_fn=q,
        env_file=tmp_path / "none.env",
        runs_root=tmp_path / "r",
        results_root=tmp_path / "res",
    )
    assert rc == 0 and len(seen) == 5
    names = sorted(p.stem for p in (tmp_path / "r" / "final" / "baseline").glob("*.jsonl"))
    assert [n.split("-")[0] for n in names] == ["t02", "t06", "t12", "t14", "t17"]
    study = json.loads(next((tmp_path / "res" / "final").glob("*.json")).read_text())
    assert study["held_out"] is True
