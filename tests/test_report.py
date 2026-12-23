import json
from pathlib import Path

from doctor.cli import main
from doctor.report import analyse

FIX = Path(__file__).parent / "fixtures" / "traces"


def test_analyse_directory_ranks_and_writes(tmp_path):
    payload = analyse(FIX, tmp_path)
    assert payload["fixture"] is False
    assert len(payload["runs"]) == len(list(FIX.glob("*.jsonl")))
    f = [x for x in payload["findings"] if x["detector"] != "D9"]
    assert [x["estimated_wasted_tokens"] for x in f] == sorted(
        (x["estimated_wasted_tokens"] for x in f), reverse=True
    )
    kinds = [x["detector"] == "D9" for x in payload["findings"]]
    assert kinds == sorted(kinds, reverse=True)
    md = (tmp_path / "report.md").read_text()
    assert "## Waste findings, ranked by estimated waste" in md
    assert "FIXTURE" not in md.split("## Runs")[0]
    assert json.loads((tmp_path / "findings.json").read_text())["version"] == 1


def test_clean_run_report_says_nothing_fired(tmp_path):
    analyse(FIX / "clean.jsonl", tmp_path)
    md = (tmp_path / "report.md").read_text()
    assert "No waste detector fired." in md and "None flagged." in md


def test_cli_analyse(tmp_path, capsys):
    assert main(["analyse", str(FIX / "d3_oversized.jsonl"), "--out", str(tmp_path)]) == 0
    assert "D3" in capsys.readouterr().out
    assert (tmp_path / "report.md").exists()
