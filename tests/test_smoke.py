import json

from doctor import __version__
from doctor.cli import main


def test_version():
    assert __version__ == "0.1.0"


def test_demo_runs_offline(tmp_path, capsys):
    assert main(["demo", "--out", str(tmp_path)]) == 0
    out = capsys.readouterr().out
    assert "FIXTURE" in out
    report = (tmp_path / "report.md").read_text()
    assert report.startswith("# Agent run doctor report\n\n> FIXTURE")
    payload = json.loads((tmp_path / "findings.json").read_text())
    assert payload["fixture"] is True
    wastes = [f["estimated_wasted_tokens"] for f in payload["findings"]]
    assert wastes == sorted(wastes, reverse=True)
