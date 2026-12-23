"""repo_qa tool logic on a temporary repository (no SDK, no network)."""

import sys

import pytest

from agents.repo_qa.tools import RepoTools, ToolSettings, build_sdk_server, tool_specs


@pytest.fixture
def repo(tmp_path):
    (tmp_path / "src").mkdir()
    (tmp_path / "tests").mkdir()
    (tmp_path / ".git").mkdir()
    (tmp_path / "src" / "a.py").write_text("".join(f"line {i}\n" for i in range(1, 451)))
    (tmp_path / "src" / "b.py").write_text("def analyze_pair():\n    return 1\n")
    (tmp_path / "tests" / "test_b.py").write_text("def test_b():\n    assert True\n")
    return tmp_path


def test_list_files_skips_git_and_marks_dirs(repo):
    text, err = RepoTools(repo).list_files(".")
    assert not err
    assert text.splitlines() == ["src/", "tests/"]


def test_read_file_paginates(repo):
    t = RepoTools(repo)
    text, err = t.read_file("src/a.py")
    assert not err and text.startswith("1: line 1")
    assert "next start_line=201" in text
    text, _ = t.read_file("src/a.py", start_line=401)
    assert text.splitlines()[-1] == "450: line 450"


def test_helpful_vs_terse_errors(repo):
    text, err = RepoTools(repo).read_file("a.py")
    assert err and "Did you mean: src/a.py" in text
    text, err = RepoTools(repo, ToolSettings(helpful_errors=False)).read_file("a.py")
    assert err and text == "Error."


def test_paths_cannot_escape_repo(repo):
    text, err = RepoTools(repo).read_file("../outside.txt")
    assert err and "outside the repository" in text


def test_search_and_pagination(repo):
    t = RepoTools(repo, ToolSettings(search_max_results=5))
    text, err = t.search(r"line \d+$", "src")
    assert not err and "pass page=2" in text
    text, _ = t.search(r"line \d+$", "src", page=2)
    assert text.splitlines()[0] == "src/a.py:6: line 6"
    text, err = t.search("(")
    assert err and "Invalid regular expression" in text


def test_unpaginated_fault_returns_everything(repo):
    text, _ = RepoTools(repo, ToolSettings(paginate=False)).read_file("src/a.py")
    assert len(text.splitlines()) == 450


def test_cursorless_pagination_fault_repeats_page(repo):
    t = RepoTools(repo, ToolSettings(page_cursor=False, search_max_results=5))
    first, _ = t.search(r"line \d+$")
    again, _ = t.search(r"line \d+$")
    assert first == again and "call again to see more" in first


def test_range_fault_rejects_unformatted_args(repo):
    t = RepoTools(repo, ToolSettings(range_arg=True))
    text, err = t.read_file("src/a.py", range="10-20")
    assert err and text.startswith("Input validation error")
    text, err = t.read_file("src/a.py", range="10:20")
    assert not err and text.startswith("10: line 10")


def test_stale_hint_fault(repo):
    text, _ = RepoTools(repo, ToolSettings(stale_hint=True)).list_files("src")
    assert "Call again" in text


def test_run_tests_uses_command_and_strips_keys(repo, monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "must-not-leak")
    cmd = [
        sys.executable,
        "-c",
        "import os,sys; print(os.environ.get('ANTHROPIC_API_KEY'), sys.argv[1])",
        "{path}",
    ]
    text, err = RepoTools(repo, ToolSettings(test_command=cmd)).run_tests("tests/test_b.py")
    assert not err
    assert "None tests/test_b.py" in text
    text, err = RepoTools(repo).run_tests("src/a.py")
    assert err and "only runs paths under tests/" in text


def test_schemas_follow_settings():
    names = [s["name"] for s in tool_specs(ToolSettings())]
    assert names == ["list_files", "read_file", "search", "run_tests"]
    plain = tool_specs(ToolSettings(plain_params=True, page_cursor=False))
    assert "description" not in plain[1]["input_schema"]["properties"]["path"]
    assert "page" not in plain[2]["input_schema"]["properties"]


def test_sdk_server_builds_in_process(repo):
    server = build_sdk_server(RepoTools(repo))
    assert server["type"] == "sdk" and server["name"] == "repo"
