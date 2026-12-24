"""compare.py on fixture traces; the eval runner with a fake query (no API call)."""

import json
import shutil
from pathlib import Path

from fixtures import sdk_stream
from fixtures.make_fixtures import render
from fixtures.traces import ALL

from doctor.cli import main
from doctor.live import eval_command

ROOT = Path(__file__).resolve().parents[1]
TASKS = str(ROOT / "evals" / "tasks.jsonl")


def _arm(tmp_path, name, fixtures):
    d = tmp_path / name
    d.mkdir()
    for f in fixtures:
        (d / f"{f}.jsonl").write_text(render(ALL[f]()))
    return d


def test_compare_fixture_arms(tmp_path, capsys):
    a = _arm(tmp_path, "baseline", ["d9_premature", "d1_repeat", "d3_oversized"])
    b = _arm(tmp_path, "revised", ["clean", "d6_exploration"])
    assert main(["compare", str(a), str(b), "--out", str(tmp_path / "out")]) == 0
    payload = json.loads((tmp_path / "out" / "compare.json").read_text())
    assert payload["a"]["runs"] == 3 and payload["b"]["runs"] == 2
    assert payload["a"]["passes"] == 0 and payload["a"]["graded"] == 1
    assert payload["b"]["passes"] == 2
    assert payload["a"]["findings"] == {"D1": 1, "D3": 1, "D9": 1}
    assert payload["b"]["findings"] == {}
    md = (tmp_path / "out" / "compare.md").read_text()
    assert "| pass | 0 of 1 (0%) | 2 of 2 (100%) |" in md


def test_compare_reports_regressions(tmp_path):
    a = _arm(tmp_path, "a", ["clean"])
    b = _arm(tmp_path, "b", ["clean"])
    # make b's run fail the same task
    f = b / "clean.jsonl"
    lines = [json.loads(x) for x in f.read_text().splitlines()]
    lines[-1]["passed"] = False
    f.write_text("".join(json.dumps(x) + "\n" for x in lines))
    from doctor.compare import compare

    p = compare(a, b, tmp_path / "o")
    assert p["tasks"] == [{"task_id": "fixture", "a": [1, 1], "b": [0, 1], "change": "regression"}]


def fake_query(*, prompt, options):
    return sdk_stream.stream()


def test_eval_dry_run(capsys, tmp_path):
    rc = main(
        [
            "eval",
            "--configs",
            "baseline,F2_unpaginated_results",
            "--study",
            "s",
            "--repo",
            str(tmp_path),
            "--reps",
            "3",
        ]
    )
    assert rc == 0
    out = capsys.readouterr().out
    assert "runs=108" in out and "dry run" in out


def test_eval_live_with_fake_query(tmp_path, monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-not-a-key")
    rc = eval_command(
        "repo_qa",
        TASKS,
        ["baseline", "F3_unhelpful_errors"],
        study="s",
        live=True,
        repo=str(tmp_path),
        reps=1,
        limit=2,
        ledger=tmp_path / "ledger.csv",
        query_fn=fake_query,
        env_file=tmp_path / "none.env",
        runs_root=tmp_path / "runs",
        results_root=tmp_path / "results",
    )
    assert rc == 0
    assert len(list((tmp_path / "runs" / "s" / "F3_unhelpful_errors").glob("*.jsonl"))) == 2
    studies = sorted(p.name for p in (tmp_path / "results" / "s").glob("*.json"))
    assert len(studies) == 2
    assert len(list((tmp_path / "results" / "s" / "raw").glob("*.jsonl"))) == 4
    assert len((tmp_path / "ledger.csv").read_text().splitlines()) == 3  # header + 2 rows
    shutil.rmtree(tmp_path / "runs")


def test_eval_refuses_when_worst_case_exceeds_cap(tmp_path, monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-not-a-key")
    configs = ["baseline"] + [p.stem for p in (ROOT / "evals" / "faults").glob("*.json")]
    rc = eval_command(
        "repo_qa",
        TASKS,
        configs,
        study="s",
        live=True,
        repo=str(tmp_path),
        reps=3,
        ledger=tmp_path / "l.csv",
        query_fn=fake_query,
    )
    assert rc == 2  # 9 configs x 54 runs x $0.05 = $24.30 > $9


def test_eval_budget_override_fits_fault_study(capsys, tmp_path):
    configs = ",".join(["baseline"] + [p.stem for p in (ROOT / "evals" / "faults").glob("*.json")])
    rc = main(
        [
            "eval",
            "--configs",
            configs,
            "--study",
            "s",
            "--repo",
            str(tmp_path),
            "--max-budget-usd",
            "0.01",
        ]
    )
    assert rc == 0
    assert "runs=486 worst case $4.86" in capsys.readouterr().out


def test_guard_hard_stop_and_abort(tmp_path, monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-not-a-key")
    common = dict(
        study="g",
        live=True,
        repo=str(tmp_path),
        reps=1,
        limit=4,
        query_fn=fake_query,
        env_file=tmp_path / "none.env",
        runs_root=tmp_path / "runs",
        results_root=tmp_path / "results",
    )
    # each fake run costs $0.000731; abort after 2 runs if mean > $0.0005
    rc = eval_command(
        "repo_qa",
        TASKS,
        ["F3_unhelpful_errors"],
        ledger=tmp_path / "a.csv",
        abort_after_runs=2,
        abort_mean_usd=0.0005,
        **common,
    )
    assert rc == 3
    assert len(list((tmp_path / "runs" / "g" / "F3_unhelpful_errors").glob("*.jsonl"))) == 2
    # hard stop: a run starts only if spent + its 0.05 budget <= 0.0512 -> 2 runs (0.000731 each)
    rc = eval_command(
        "repo_qa", TASKS, ["baseline"], ledger=tmp_path / "b.csv", stop_total_usd=0.0512, **common
    )
    assert rc == 3
    rows = (tmp_path / "b.csv").read_text().splitlines()
    assert rows[1].split(",")[5] == "2"  # calls column: ledger row written for 2 runs


def test_budget_override_reaches_live_options(tmp_path, monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-not-a-key")
    seen = []

    def q(*, prompt, options):
        seen.append(options.max_budget_usd)
        return sdk_stream.stream()

    rc = eval_command(
        "repo_qa",
        TASKS,
        ["F2_unpaginated_results"],
        study="o",
        live=True,
        repo=str(tmp_path),
        reps=1,
        limit=2,
        ledger=tmp_path / "l.csv",
        query_fn=q,
        env_file=tmp_path / "none.env",
        runs_root=tmp_path / "r",
        results_root=tmp_path / "res",
        max_budget_usd=0.01,
    )
    assert rc == 0 and seen == [0.01, 0.01]


def test_task_ids_filter_and_projection_abort(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-not-a-key")
    rc = main(["eval", "--study", "s", "--repo", str(tmp_path), "--task-ids", "h01,h02"])
    assert rc == 0 and "runs=6" in capsys.readouterr().out
    # 4 planned runs at $0.000731; after 2 the projection is $0.002924 > stop $0.0025
    rc = eval_command(
        "repo_qa",
        TASKS,
        ["baseline"],
        study="p",
        live=True,
        repo=str(tmp_path),
        reps=1,
        limit=4,
        ledger=tmp_path / "l.csv",
        query_fn=fake_query,
        env_file=tmp_path / "none.env",
        runs_root=tmp_path / "r",
        results_root=tmp_path / "res",
        max_budget_usd=0.0001,
        stop_total_usd=0.0025,
        abort_after_runs=2,
    )
    assert rc == 3
    assert "projected ledger" in capsys.readouterr().err
