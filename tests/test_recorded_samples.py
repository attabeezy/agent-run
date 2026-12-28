"""Checks on the real recorded traces committed under results/ (not fixtures)."""

import json
from pathlib import Path

import pytest

from doctor.detectors import run_detectors
from doctor.normalize import load_trace
from doctor.record import USAGE_KEYS, dedupe_usage, redact

RAW = sorted((Path(__file__).resolve().parents[1] / "results").glob("*/raw/*.jsonl"))


def test_samples_exist():
    assert RAW


@pytest.mark.parametrize("path", RAW, ids=lambda p: p.name)
def test_sample_is_redacted(path):
    text = path.read_text()
    for line in map(json.loads, text.splitlines()):
        assert redact(line, "/home/ci-nobody") == line
    assert "/home/ci-nobody" not in text
    assert "sk-ant-" not in text


@pytest.mark.parametrize("path", RAW, ids=lambda p: p.name)
def test_real_usage_dedupe(path):
    """On real traces the per-message_id sum matches ResultMessage.usage for input and
    cache fields; output_tokens per message is a streaming snapshot and comes up short."""
    lines = [json.loads(x) for x in path.read_text().splitlines()]
    result = next(x for x in lines if x["type"] == "result")
    got = dedupe_usage(x for x in lines if x["type"] == "assistant")
    for k in USAGE_KEYS:
        if k == "output_tokens":
            assert got[k] <= result["usage"][k]
        else:
            assert got[k] == result["usage"][k], k
    tr = load_trace(path)
    assert sum(s.output_tokens for s in tr.steps) == result["usage"]["output_tokens"]


@pytest.mark.parametrize("path", RAW, ids=lambda p: p.name)
def test_sample_normalizes_and_detectors_run(path):
    tr = load_trace(path)
    # Held-out final runs are on Sonnet; everything else is Haiku.
    expected = (
        "claude-sonnet-5-5" if path.parent.parent.name == "held-out-final" else "claude-haiku-5-5"
    )
    assert tr.run.model == expected
    for f in run_detectors(tr):
        json.dumps(f.to_dict())
