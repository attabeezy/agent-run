"""Fault scoring on fixture traces standing in for fault runs (no real runs)."""

import json

from fixtures.make_fixtures import render
from fixtures.traces import ALL

from doctor.faultscore import write_scores


def _dir(root, name, fixtures):
    d = root / name
    d.mkdir(parents=True)
    for f in fixtures:
        (d / f"{f}.jsonl").write_text(render(ALL[f]()))
    return d


def test_scores(tmp_path):
    labels = tmp_path / "labels"
    labels.mkdir()
    (labels / "FA.json").write_text(json.dumps({"expected_detectors": ["D3"], "also_possible": []}))
    (labels / "FB.json").write_text(
        json.dumps({"expected_detectors": ["D4"], "also_possible": ["D1"]})
    )
    root = tmp_path / "faults"
    _dir(root, "FA", ["d3_oversized", "clean"])  # 1 of 2 detected
    _dir(root, "FB", ["d1_repeat"])  # D4 not implemented: miss; D1 lenient
    clean = _dir(tmp_path, "clean", ["clean", "d6_exploration", "d9_premature"])  # D9 = false alarm
    p = write_scores(root, clean, labels, tmp_path / "out")
    fa, fb = p["rows"]
    assert fa["recall"] == "1 of 2 (50%)" and fa["fault_detected"]
    assert fb["detected_runs"] == 0 and fb["expected_implemented"] == []
    assert p["clean"]["findings"] == 1 and p["clean"]["false_alarms_per_clean_run"] == 0.333
    # findings: FA d3 -> D3 (tp); FB d1 -> D1 (lenient); clean d9_premature -> D9 (false alarm)
    assert p["summary"]["precision"] == "1 of 3 (33%)"
    assert p["summary"]["precision_lenient"] == "2 of 3 (67%)"
    md = (tmp_path / "out" / "fault-study.md").read_text()
    assert "D4 (not implemented)" in md


def test_rule_level_scoring(tmp_path):
    labels = tmp_path / "labels"
    labels.mkdir()
    (labels / "F3_unhelpful_errors.json").write_text(
        json.dumps({"expected_detectors": ["D2"], "also_possible": []})
    )
    root = tmp_path / "faults"
    # d2_retry hits errors (eligible, detected); clean has no error (not eligible)
    _dir(root, "F3_unhelpful_errors", ["d2_retry", "clean"])
    clean = _dir(tmp_path, "clean", ["clean"])
    p = write_scores(root, clean, labels, tmp_path / "out")
    (r,) = p["rows"]
    assert r["recall"] == "1 of 2 (50%)"
    assert r["rule_runs"] == 1 and r["rule_recall"] == "1 of 1 (100%)"
    assert p["summary"]["recall_rule_level"] == "1 of 1 (100%)"
