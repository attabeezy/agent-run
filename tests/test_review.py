"""Model reviewer with a fake client (no API call)."""

import json
from pathlib import Path
from types import SimpleNamespace

from doctor.cli import main
from doctor.detectors import run_detectors
from doctor.normalize import load_trace
from doctor.review import REVIEW_SCHEMA, build_request, review_command, review_finding, span_text

FIX = Path(__file__).parent / "fixtures" / "traces"
VERDICT = {
    "agrees_with_rule": True,
    "cause": "Error text gives no reason, so the agent retried.",
    "suggested_change": "Return 'File not found: X. Did you mean Y?'",
    "change_target": "tool_implementation",
    "evidence_turns": [2, 3],
    "confidence": "high",
}


class FakeClient:
    def __init__(self):
        self.calls = []
        self.messages = self

    def create(self, **kw):
        self.calls.append(kw)
        return SimpleNamespace(
            content=[
                SimpleNamespace(type="thinking", thinking="..."),
                SimpleNamespace(type="text", text=json.dumps(VERDICT)),
            ],
            usage=SimpleNamespace(input_tokens=900, output_tokens=150),
        )


def test_request_contains_only_flagged_span():
    tr = load_trace(FIX / "demo.jsonl")
    d3 = next(f for f in run_detectors(tr) if f.detector == "D3")  # turn 1
    text = span_text(tr, d3)
    assert "[turn 1]" in text and "[turn 2]" in text and "[turn 4]" not in text
    req = build_request(tr, d3, {"read_file": "Read a file."})
    assert req["model"] == "claude-haiku-5-5"
    assert req["output_config"]["format"]["schema"] is REVIEW_SCHEMA
    assert "temperature" not in req and "top_p" not in req
    assert "<span>" in req["messages"][0]["content"]


def test_review_reads_text_block_by_type():
    tr = load_trace(FIX / "d2_retry.jsonl")
    f = next(f for f in run_detectors(tr) if f.detector == "D2")
    r = review_finding(FakeClient(), tr, f)
    assert r.verdict == VERDICT and r.input_tokens == 900


def test_review_command_dry_and_fake_live(tmp_path, capsys):
    assert main(["review", str(FIX / "demo.jsonl")]) == 0
    assert "dry run" in capsys.readouterr().out
    client = FakeClient()
    rc = review_command(
        str(FIX / "demo.jsonl"),
        live=True,
        out=str(tmp_path),
        client=client,
        ledger=tmp_path / "ledger.csv",
    )
    assert rc == 0 and len(client.calls) == 5
    md = (tmp_path / "report.md").read_text()
    assert "Model review (claude-haiku-5-5, agrees with the rule" in md
    row = (tmp_path / "ledger.csv").read_text().splitlines()[1].split(",")
    assert row[2] == "doctor review" and row[11] == "api_usage_x_price"
    assert float(row[10]) == round(5 * (900 * 0.1 + 150 * 0.5) / 1e6, 6)


def test_review_uses_the_runs_own_tool_descriptions():
    from doctor.review import _tool_descs

    base = _tool_descs("baseline")
    assert _tool_descs("F1_vague_descriptions")["read_file"] != base["read_file"]
    assert "fresh=true" in _tool_descs("G1_stale_cache_unless_fresh")["read_file"]
    assert _tool_descs("no-such-config") == base


def test_review_detector_filter(capsys):
    assert main(["review", str(FIX / "demo.jsonl"), "--detectors", "D2"]) == 0
    assert "findings to review: 1;" in capsys.readouterr().out


def test_review_request_includes_the_runs_input_schemas():
    from doctor.review import _tool_schemas

    tr = load_trace(FIX / "d2_retry.jsonl")
    f = next(f for f in run_detectors(tr) if f.detector == "D2")
    req = build_request(tr, f, {"read_file": "d"}, _tool_schemas("F5_undocumented_argument_format"))
    text = req["messages"][0]["content"]
    assert "input schemas" in text and '"range"' in text
