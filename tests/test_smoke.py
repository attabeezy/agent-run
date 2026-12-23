import json

from doctor import __version__
from doctor.cli import main


def test_version():
    assert __version__ == "0.1.0"


def test_demo_recorded_runs_offline(tmp_path, capsys):
    assert main(["demo", "--out", str(tmp_path)]) == 0
    assert "RECORDED" in capsys.readouterr().out
    payload = json.loads((tmp_path / "findings.json").read_text())
    assert payload["fixture"] is False
    assert payload["runs"][0]["run_id"] == "t05-baseline-0"
    assert payload["runs"][0]["outcome"] == "pass"


def test_demo_fixture_runs_offline(tmp_path, capsys):
    assert main(["demo", "--fixture", "--out", str(tmp_path)]) == 0
    out = capsys.readouterr().out
    assert "FIXTURE" in out
    report = (tmp_path / "report.md").read_text()
    assert report.startswith("# Agent run doctor report\n\n> FIXTURE")
    payload = json.loads((tmp_path / "findings.json").read_text())
    assert payload["fixture"] is True
    found = payload["findings"]
    assert found[0]["detector"] == "D9"  # failed run listed first, apart from waste
    wastes = [f["estimated_wasted_tokens"] for f in found[1:]]
    assert wastes == sorted(wastes, reverse=True)
