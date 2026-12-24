"""Each detector against hand-written positive and negative FIXTURE traces."""

import json
from pathlib import Path

import pytest
from fixtures.make_fixtures import render
from fixtures.traces import ALL

from doctor.detectors import (
    D3_MAX_RESULT_CHARS,
    detect_d1,
    detect_d2,
    detect_d3,
    detect_d5,
    detect_d6,
    detect_d9,
    run_detectors,
)
from doctor.normalize import load_trace

FIX = Path(__file__).parent / "fixtures" / "traces"


def t(name):
    return load_trace(FIX / f"{name}.jsonl")


def test_committed_fixtures_match_builder():
    for name, fn in ALL.items():
        assert (FIX / f"{name}.jsonl").read_text() == render(fn()), name


def test_clean_run_has_no_findings():
    assert run_detectors(t("clean")) == []


def test_d1_positive():
    (f,) = detect_d1(t("d1_repeat"))
    assert f.turns == [1, 3, 4]
    assert f.data["repeats"] == 2
    # two repeats: 100 output tokens each (1 call per turn) + 22 chars // 4 = 5 tokens each
    assert f.estimated_wasted_tokens == 2 * (100 + 5)
    assert f.evidence and f.suggested_change


@pytest.mark.parametrize("name", ["clean", "d1_state_change", "d2_retry", "d6_exploration"])
def test_d1_negative(name):
    assert detect_d1(t(name)) == []


def test_d2_positive():
    (f,) = detect_d2(t("d2_retry"))
    assert f.turns == [1, 2, 3]
    assert f.data["retries"] == 2
    assert "Error." in f.evidence[0]


@pytest.mark.parametrize("name", ["clean", "d2_fixed", "d5_invalid_args"])
def test_d2_negative(name):
    assert detect_d2(t(name)) == []


def test_d3_positive():
    (f,) = detect_d3(t("d3_oversized"))
    assert f.turns == [1]
    assert f.estimated_wasted_tokens == (80_000 - D3_MAX_RESULT_CHARS) // 4
    assert f.severity == "high"


def test_d3_negative_and_threshold():
    assert detect_d3(t("clean")) == []  # 15,000-char result is under the threshold
    assert len(detect_d3(t("clean"), max_chars=10_000)) == 1


def test_d5_positive():
    (f,) = detect_d5(t("d5_invalid_args"))
    assert f.turns == [1, 2]
    assert f.data["invalid_calls"] == 2


@pytest.mark.parametrize("name", ["clean", "d2_fixed", "d2_retry"])
def test_d5_negative(name):
    assert detect_d5(t(name)) == []


def test_d6_cycle_positive():
    (f,) = detect_d6(t("d6_loop"))
    assert f.confidence == "high"
    assert f.data == {"period": 2, "repeats": 3}
    assert f.turns == [1, 2, 3, 4, 5, 6]


def test_d6_limit_positive():
    (f,) = detect_d6(t("d6_limit"))
    assert f.confidence == "medium"
    assert "error_max_turns" in f.evidence[0]
    assert len(f.turns) == 6


@pytest.mark.parametrize("name", ["clean", "d6_exploration", "d1_repeat"])
def test_d6_negative(name):
    assert detect_d6(t(name)) == []


def test_d6_subsumes_d1_in_run_detectors():
    found = {f.detector for f in run_detectors(t("d6_loop"))}
    assert "D6" in found and "D1" not in found


def test_d9_positive():
    (f,) = detect_d9(t("d9_premature"))
    assert f.severity == "high"
    assert "42" in f.evidence[0]
    assert f.estimated_wasted_tokens == 2000 + 200


@pytest.mark.parametrize("name", ["clean", "d9_honest_fail", "d1_repeat"])
def test_d9_negative(name):
    # clean passes, honest_fail hedges, d1_repeat is ungraded
    assert detect_d9(t(name)) == []


def test_findings_are_json_serialisable():
    for name in ALL:
        for f in run_detectors(t(name)):
            json.dumps(f.to_dict())


def test_demo_fixture_shows_several_patterns():
    found = {f.detector for f in run_detectors(t("demo"))}
    assert found == {"D1", "D2", "D3", "D5", "D9"}


def _d9_trace(final, model_usage=None):
    from fixtures.traces import SEARCH_A, Turn, build

    from doctor.normalize import normalize

    lines = build("d9x", [Turn([SEARCH_A]), Turn(text=final)], grade=False)
    if model_usage:
        next(x for x in lines if x["type"] == "result")["model_usage"] = model_usage
    return normalize(lines)


def test_d9_not_found_answer_is_honest():
    assert detect_d9(_d9_trace("I searched src and tests.\nANSWER: not found\nEVIDENCE: -")) == []


def test_d9_hedge_in_reasoning_does_not_hide_confident_answer():
    text = "I could not open one file, but the constant is clear.\nANSWER: 5\nEVIDENCE: x.py:9"
    (f,) = detect_d9(_d9_trace(text))
    assert "'5'" in f.evidence[0]


def test_d9_counts_all_billed_tokens():
    mu = {
        "claude-haiku-5-5": {
            "inputTokens": 1240,
            "outputTokens": 300,
            "cacheReadInputTokens": 4000,
            "cacheCreationInputTokens": 2000,
        }
    }
    (f,) = detect_d9(_d9_trace("ANSWER: 5", model_usage=mu))
    assert f.estimated_wasted_tokens == 1240 + 300 + 4000 + 2000


def test_parallel_identical_calls_are_not_repeats_or_retries():
    from fixtures.traces import READ_A, Call, Turn, build

    from doctor.normalize import normalize

    err = Call("read_file", {"path": "x.py"}, "Error.", is_error=True)
    tr = normalize(build("par", [Turn([READ_A, READ_A]), Turn([err, err]), Turn(text="1")]))
    assert detect_d1(tr) == [] and detect_d2(tr) == []


def test_d6_limit_evidence_names_turn_units():
    (f,) = detect_d6(t("d6_limit"))
    assert "SDK num_turns 8 of max_turns 8" in f.evidence[0] and "model turns" in f.evidence[0]


def test_d5_pattern_is_narrow():
    from doctor.detectors import D5_PATTERN

    assert D5_PATTERN.search("Input validation error: 'path' is a required property")
    assert D5_PATTERN.search("'abc' does not match '^[0-9]+$'")
    assert D5_PATTERN.search("Input validation error: range does not match the required format")
    assert not D5_PATTERN.search("path pattern does not match any file")


def test_persisted_output_seen_by_d1_and_d3():
    """Claude Code persists big results to a file (path differs per call) and shows a preview.
    Shape taken from real fault-study trace t08-F2_unpaginated_results-0."""
    from fixtures.traces import Call, Turn, build

    from doctor.normalize import normalize

    def big(n):
        return Call(
            "read_file",
            {"path": "scripts/big.py"},
            f"<persisted-output>\nOutput too large (51.8KB). Full output saved to: "
            f"/tmp/x/{n}.txt\n\nPreview (first 2KB):\n1: import os\n",
        )

    tr = normalize(build("persist", [Turn([big(1)]), Turn([big(2)]), Turn(text="ANSWER: x")]))
    (d1,) = detect_d1(tr)
    assert d1.turns == [1, 2]
    d3 = detect_d3(tr)
    assert len(d3) == 2 and d3[0].estimated_wasted_tokens == 0
    assert d3[0].data["persisted"] and "preview" in d3[0].evidence[0]
