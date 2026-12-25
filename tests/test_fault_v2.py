"""Fault study v2 knobs and label rules. All traces here are hand-written FIXTURES."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

import pytest

from agents.repo_qa.config import load_config
from agents.repo_qa.tools import (
    TRANSIENT_ERROR,
    RepoTools,
    ToolSettings,
    tool_descriptions,
    tool_schemas,
)
from doctor import faultscore_v2 as v2
from doctor.detectors import D5_PATTERN
from doctor.normalize import normalize
from tests.fixtures.traces import Call, Turn, build

V2_DIR = Path(__file__).resolve().parents[1] / "evals" / "faults_v2"
V2_IDS = sorted(p.stem for p in V2_DIR.glob("*.json"))


def _repo(tmp_path: Path) -> Path:
    r = tmp_path / "repo"
    (r / "src").mkdir(parents=True)
    (r / "tests").mkdir()
    (r / "src" / "engine.py").write_text("LIMIT = 5\n")
    (r / "tests" / "test_engine.py").write_text("from src.engine import LIMIT\n")
    return r


def _git_repo(tmp_path: Path) -> tuple[Path, str]:
    r = _repo(tmp_path)
    git = ["git", "-C", str(r), "-c", "user.name=f", "-c", "user.email=f@example.invalid"]
    subprocess.run([*git, "init", "-q"], check=True)
    subprocess.run([*git, "add", "."], check=True)
    subprocess.run([*git, "commit", "-qm", "old"], check=True)
    old = subprocess.run([*git, "rev-parse", "--short", "HEAD"], capture_output=True, text=True)
    (r / "src" / "engine.py").write_text("LIMIT = 9\n")
    (r / "src" / "new.py").write_text("X = 1\n")
    subprocess.run([*git, "add", "."], check=True)
    subprocess.run([*git, "commit", "-qm", "new"], check=True)
    return r, old.stdout.strip()


def test_every_v2_fault_loads_and_is_labelled_before_running():
    assert V2_IDS == [
        "G1_stale_cache_unless_fresh",
        "G2_answer_beyond_first_page",
        "G3_intermittent_errors",
        "G4_related_files_no_stop",
    ]
    for fid in V2_IDS:
        lab = json.loads((V2_DIR / f"{fid}.json").read_text())
        assert lab["labelled_before_any_run"] and lab["label_rule"]
        assert load_config(fid).config_id == fid
    g4 = load_config("G4_related_files_no_stop")
    assert g4.max_turns == 20 and "Stop as soon" not in g4.system_prompt


def test_planted_v2_text_does_not_copy_a_detector_pattern():
    assert not D5_PATTERN.search(TRANSIENT_ERROR)
    desc = " ".join(tool_descriptions(ToolSettings(stale_ref="x")).values())
    assert not D5_PATTERN.search(desc)


def test_g3_every_third_call_fails(tmp_path):
    t = RepoTools(_repo(tmp_path), ToolSettings(transient_error_every=3))
    out = [t.dispatch("read_file", {"path": "src/engine.py"}) for _ in range(6)]
    assert [e for _, e in out] == [False, False, True, False, False, True]
    assert out[2] == (TRANSIENT_ERROR, True)


def test_g2_src_hits_last_and_small_pages(tmp_path):
    t = RepoTools(_repo(tmp_path), ToolSettings(src_last=True, search_max_results=1))
    text, _ = t.search("LIMIT")
    assert text.startswith("tests/test_engine.py") and "pass page=2" in text
    assert t.search("LIMIT", page=2)[0].startswith("src/engine.py")


def test_g4_related_footer(tmp_path):
    t = RepoTools(_repo(tmp_path), ToolSettings(related_footer=True))
    assert t.read_file("src/engine.py")[0].endswith("Related files: tests/test_engine.py")
    assert "Related" not in RepoTools(_repo(tmp_path / "b")).read_file("src/engine.py")[0]


def test_g1_stale_unless_fresh(tmp_path):
    repo, old = _git_repo(tmp_path)
    s = ToolSettings(stale_ref=old)
    t = RepoTools(repo, s)
    assert "LIMIT = 5" in t.read_file("src/engine.py")[0]
    assert "LIMIT = 9" in t.read_file("src/engine.py", fresh=True)[0]
    assert "X = 1" in t.read_file("src/new.py")[0]  # cache miss falls through
    assert "fresh" in tool_schemas(s)["read_file"]["properties"]
    assert "fresh" not in tool_schemas(ToolSettings())["read_file"]["properties"]
    assert (
        subprocess.run(
            ["git", "-C", str(repo), "status", "--porcelain"], capture_output=True, text=True
        ).stdout
        == ""
    )


def _trace(calls: list[Call], task: str = "t01", subtype: str = "success"):
    lines = build("fx", [Turn(calls=calls), Turn(text="ANSWER: 1")], task_id=task, subtype=subtype)
    return normalize(lines, None)


def test_label_rules_on_fixture_traces(tmp_path):
    assert v2.g3_exposed(_trace([Call("read_file", {"path": "a"}, TRANSIENT_ERROR, is_error=True)]))
    assert not v2.g3_exposed(_trace([Call("read_file", {"path": "a"}, "1: x")]))
    assert v2.g2_exposed(
        _trace([Call("read_file", {"path": "a"}, "[lines 1-25 of 90; next start_line=26]")])
    )
    assert not v2.g2_exposed(_trace([Call("read_file", {"path": "a"}, "1: x")]))
    rule = v2.g4_over_explored({"t01": 2})
    five = [Call("read_file", {"path": f"f{i}"}, "x") for i in range(5)]
    assert rule(_trace(five)) and not rule(_trace(five[:4]))
    assert rule(_trace(five[:1], subtype="error_max_turns"))


def test_g1_label_rule_replays_calls(tmp_path, monkeypatch):
    repo, old = _git_repo(tmp_path)
    monkeypatch.setattr(v2, "G1_STALE_REF", old)
    rule = v2.g1_exposed(repo)
    assert rule(_trace([Call("read_file", {"path": "src/engine.py"}, "1: LIMIT = 5")]))
    assert not rule(_trace([Call("read_file", {"path": "src/engine.py", "fresh": True}, "")]))
    assert not rule(_trace([Call("read_file", {"path": "src/new.py"}, "1: X = 1")]))


@pytest.mark.parametrize("fid", V2_IDS)
def test_v2_label_rules_match_fault_files(fid):
    lab = json.loads((V2_DIR / f"{fid}.json").read_text())
    assert lab["study"] == "fault-study-v2" and lab["expected_detectors"]


def test_eval_b_revised_config_only_changes_descriptions():
    base, rev = load_config("G1_stale_cache_unless_fresh"), load_config("G1R_fresh_guidance")
    assert rev.system_prompt == base.system_prompt and rev.max_turns == base.max_turns
    assert rev.tool_settings.stale_ref == base.tool_settings.stale_ref
    descs = tool_descriptions(rev.tool_settings)
    assert all("Pass fresh=true on every call" in descs[n] for n in ("read_file", "search"))
