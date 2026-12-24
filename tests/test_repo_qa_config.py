"""repo_qa config, planted-fault files, tasks file and graders (offline)."""

import json
from pathlib import Path

import pytest

from agents.repo_qa.config import SYSTEM_PROMPT, AgentConfig, load_config
from evals.graders import extract_answer, grade

ROOT = Path(__file__).resolve().parents[1]
FAULTS = sorted((ROOT / "evals" / "faults").glob("*.json"))
TASKS = [json.loads(x) for x in (ROOT / "evals" / "tasks.jsonl").read_text().splitlines()]
IMPLEMENTED = {"D1", "D2", "D3", "D5", "D6", "D9"}


def test_baseline_config_values():
    cfg = load_config()
    assert cfg.model == "claude-haiku-5-5"
    assert cfg.max_turns == 12 and cfg.max_budget_usd == 0.05
    assert [t["name"] for t in cfg.tool_list()] == [
        "mcp__repo__list_files",
        "mcp__repo__read_file",
        "mcp__repo__search",
        "mcp__repo__run_tests",
    ]


def test_options_restrict_tools(tmp_path):
    opts = AgentConfig().options(tmp_path, api_key="test-not-a-key")
    assert opts.tools == [] and opts.setting_sources == []
    assert opts.permission_mode == "dontAsk" and opts.strict_mcp_config
    assert opts.max_turns == 12 and opts.max_budget_usd == 0.05
    assert opts.system_prompt == SYSTEM_PROMPT
    assert set(opts.mcp_servers) == {"repo"}


def test_eight_faults_labelled_before_running():
    assert len(FAULTS) == 8
    for path in FAULTS:
        f = json.loads(path.read_text())
        assert f["id"] == path.stem
        assert f["labelled_before_any_run"] is True and f["labelled_on"] == "2026-12-23"
        assert f["expected_detectors"] and f["rationale"]


@pytest.mark.parametrize("path", FAULTS, ids=lambda p: p.stem)
def test_each_fault_changes_the_config(path):
    base = load_config()
    cfg = load_config(path.stem)
    assert cfg.config_id == path.stem
    changed = (
        cfg.system_prompt != base.system_prompt
        or cfg.tool_settings != base.tool_settings
        or cfg.max_turns != base.max_turns
    )
    assert changed


def test_unimplemented_expected_detector_is_flagged():
    # Every fault whose primary label is not implemented must say so in its rationale.
    for path in FAULTS:
        f = json.loads(path.read_text())
        missing = set(f["expected_detectors"]) - IMPLEMENTED
        if missing:
            assert "not implemented" in f["rationale"]


def test_tasks_file_shape():
    assert 15 <= len(TASKS) <= 20
    assert len({t["id"] for t in TASKS}) == len(TASKS)
    assert sum(t["held_out"] for t in TASKS) == 5
    for t in TASKS:
        assert t["repo"] == "ibn-llm@f425ea5" and t["source"] and t["question"]
        assert t["grader"] in {"exact", "number", "contains_all", "regex"}


@pytest.mark.parametrize("task", TASKS, ids=lambda t: t["id"])
def test_grader_accepts_reference_answer(task):
    want = task["answer"]
    reference = ", ".join(want) if isinstance(want, list) else want
    if task["grader"] == "regex":
        reference = {"t11": "1..65535", "t15": "malformed, unsupported, invalid_semantics"}[
            task["id"]
        ]
    ok, _ = grade(task, f"Some reasoning.\nANSWER: {reference}\nEVIDENCE: x:1")
    assert ok
    bad, _ = grade(task, "ANSWER: not found")
    assert not bad


def test_extract_answer_takes_last_answer_line():
    assert extract_answer("ANSWER: 1\nmore\n**ANSWER**: `ODL`") == "`ODL`"


def test_model_switch_sets_budget():
    cfg = load_config(model="claude-sonnet-5-5")
    assert cfg.model == "claude-sonnet-5-5" and cfg.max_budget_usd == 0.10
    f = load_config("F4_missing_stop_condition", model="claude-sonnet-5-5")
    assert f.max_budget_usd == 0.10 and f.max_turns == 20
    with pytest.raises(ValueError):
        load_config(model="claude-opus-5-5")


def _task(tid):
    return next(t for t in TASKS if t["id"] == tid)


def test_grader_edge_cases():
    # number: without an ANSWER line, the last line is used, not the first number anywhere
    assert not grade(_task("t01"), "There are 4 controllers.\nI think 70.")[0]
    assert grade(_task("t01"), "There are 4 controllers.\n74")[0]
    # contains_all: extra items fail
    assert grade(_task("t10"), "ANSWER: eth_dst and eth_src")[0]
    assert not grade(_task("t10"), "ANSWER: eth_src, eth_dst, in_port")[0]
    # exact is whitespace-insensitive
    assert grade(_task("t16"), "ANSWER: >=3.12, <3.13")[0]
