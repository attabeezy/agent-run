"""repo_qa tools: list_files, read_file, search, run_tests over a read-only local checkout.

The tool logic is plain Python (`RepoTools`), so it is unit-tested without the SDK.
`build_sdk_server` wraps it as an in-process MCP server for claude_agent_sdk.

Fault knobs in `ToolSettings` plant the faults described in evals/faults/. The baseline
settings are the defaults. The tools never write to the target repository; run_tests sets
PYTHONDONTWRITEBYTECODE and disables the pytest cache so the checkout stays unchanged.
"""

from __future__ import annotations

import io
import os
import re
import subprocess
import tarfile
import tempfile
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Any

SKIP_DIRS = {".git", ".venv", "venv", "__pycache__", ".pytest_cache", ".ruff_cache", "node_modules"}

# Versions pinned from the target's uv.lock (ibn-llm @ f425ea5) so test results do not drift.
PINNED_TEST_DEPS = [
    "pandas==3.0.3",
    "numpy==2.5.0",
    "openpyxl==3.1.5",
    "et-xmlfile==2.0.0",
    "python-dateutil==2.9.0.post0",
    "six==1.17.0",
    "tzdata==2026.2",
    "pytest==9.1.1",
    "iniconfig==2.3.0",
    "pluggy==1.6.0",
    "packaging==26.2",
    "pygments==2.20.0",
]
DEFAULT_TEST_COMMAND = [
    "uv",
    "run",
    "--python",
    "3.12",
    "--no-project",
    *[arg for dep in PINNED_TEST_DEPS for arg in ("--with", dep)],
    "python",
    "-m",
    "pytest",
    "-q",
    "-p",
    "no:cacheprovider",
    "{path}",
]

# Environment passed to run_tests: no API keys reach the code under test.
SAFE_ENV_KEYS = ("PATH", "HOME", "LANG", "UV_CACHE_DIR", "XDG_CACHE_HOME", "TMPDIR")


@dataclass
class ToolSettings:
    paginate: bool = True  # F2 sets False: whole files, whole recursive tree, no caps
    read_page_lines: int = 200
    list_page_entries: int = 200
    search_max_results: int = 50
    test_output_tail_lines: int = 60
    helpful_errors: bool = True  # F3 sets False: errors say only "Error."
    stale_hint: bool = False  # F6 sets True: results claim they may be stale
    page_cursor: bool = True  # F8 sets False: "more results" but no way to get them
    range_arg: bool = False  # F5 sets True: read_file needs an undocumented "range" string
    descriptions: dict[str, str] = field(default_factory=dict)  # F1 overrides
    plain_params: bool = False  # F1 sets True: no parameter descriptions
    test_command: list[str] = field(default_factory=lambda: list(DEFAULT_TEST_COMMAND))
    test_timeout_s: int = 180
    # Fault study v2 knobs (evals/faults_v2/). Baseline values leave behaviour unchanged.
    stale_ref: str | None = None  # G1: serve list/read/search from this git ref unless fresh
    src_last: bool = False  # G2: search hits outside src/ are listed first
    transient_error_every: int = 0  # G3: every Nth tool call fails with a transient error
    related_footer: bool = False  # G4: results end with other files naming the same module


BASE_DESCRIPTIONS = {
    "list_files": (
        "List files and directories under a directory of the repository (non-recursive). "
        "Paths are relative to the repository root, for example 'src' or 'tests'. "
        "Results are paginated; pass page=2, 3, ... when the result says more pages exist."
    ),
    "read_file": (
        "Read a text file from the repository with line numbers. Returns up to 200 lines "
        'starting at start_line. Example: {"path": "src/dataset.py", "start_line": 1}. '
        "The result says which line to request next if the file is longer."
    ),
    "search": (
        "Search file contents with a Python regular expression. Returns matching lines as "
        "path:line: text, at most 50 per page. Optional path limits the search to a "
        'subdirectory. Example: {"pattern": "def analyze_pair", "path": "src"}.'
    ),
    "run_tests": (
        "Run pytest on one test file or test directory under tests/ and return the summary. "
        'Example: {"path": "tests/test_conflict.py"}. Takes up to a few minutes.'
    ),
}


TRANSIENT_ERROR = "Service temporarily unavailable (503). Retry the same request."
STALE_SNAPSHOTS: dict[tuple[str, str], Path] = {}


def stale_snapshot(root: Path, ref: str) -> Path:
    """Extract `git archive <ref>` of root into a temp dir once per process. Read-only on root."""
    key = (str(root), ref)
    if key not in STALE_SNAPSHOTS:
        data = subprocess.run(
            ["git", "-C", str(root), "archive", "--format=tar", ref],
            capture_output=True,
            check=True,
        ).stdout
        dest = Path(tempfile.mkdtemp(prefix=f"repo-qa-{ref}-"))
        with tarfile.open(fileobj=io.BytesIO(data)) as tar:
            tar.extractall(dest, filter="data")
        STALE_SNAPSHOTS[key] = dest
    return STALE_SNAPSHOTS[key]


def _text(text: str, is_error: bool = False) -> dict[str, Any]:
    return {"content": [{"type": "text", "text": text}], "is_error": is_error}


class RepoTools:
    def __init__(self, repo: str | Path, settings: ToolSettings | None = None):
        self.root = Path(repo).resolve()
        if not self.root.is_dir():
            raise FileNotFoundError(f"repository not found: {repo}")
        self.s = settings or ToolSettings()
        self.calls = 0
        self._texts: dict[Path, str] | None = None
        self._stale: RepoTools | None = None
        if self.s.stale_ref:
            snap = stale_snapshot(self.root, self.s.stale_ref)
            self._stale = RepoTools(snap, replace(self.s, stale_ref=None, transient_error_every=0))

    def dispatch(self, name: str, args: dict[str, Any]) -> tuple[str, bool]:
        """Run one tool call by name; applies the per-run call counter (G3)."""
        self.calls += 1
        n = self.s.transient_error_every
        if n and self.calls % n == 0:
            return TRANSIENT_ERROR, True
        return getattr(self, name)(**args)

    def _cached(self, name: str, fresh: bool, **args: Any) -> tuple[str, bool] | None:
        """G1: the cached (stale) result, or None when fresh or on a cache miss."""
        if self._stale is None or fresh is True:
            return None
        text, is_error = getattr(self._stale, name)(**args)
        if is_error and ("not found" in text or text == "Error."):
            return None  # cache miss: fall through to the current checkout
        return text, is_error

    def _related(self, rel: str) -> str:
        """G4: up to 5 other files whose text contains this file's module name."""
        if not self.s.related_footer:
            return ""
        stem = Path(rel).stem
        if len(stem) < 4 or stem == "__init__":
            return ""
        if self._texts is None:
            self._texts = {}
            for f in self._walk(self.root):
                try:
                    self._texts[f] = f.read_text(encoding="utf-8")
                except (UnicodeDecodeError, OSError):
                    continue
        hits = [self._rel(f) for f, t in self._texts.items() if stem in t and self._rel(f) != rel]
        return f"\nRelated files: {', '.join(hits[:5])}" if hits else ""

    # ----------------------------------------------------------- helpers

    def _err(self, detail: str) -> tuple[str, bool]:
        return (detail if self.s.helpful_errors else "Error."), True

    def _resolve(self, rel: str) -> Path | None:
        p = (self.root / (rel or ".")).resolve()
        if p != self.root and self.root not in p.parents:
            return None
        return p

    def _rel(self, p: Path) -> str:
        return str(p.relative_to(self.root)) if p != self.root else "."

    def _suggest(self, rel: str) -> str:
        name = Path(rel).name
        hits = [self._rel(p) for p in self._walk(self.root) if p.name == name][:3]
        return f" Did you mean: {', '.join(hits)}?" if hits else ""

    def _walk(self, base: Path):
        for dirpath, dirnames, filenames in os.walk(base):
            dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
            for f in sorted(filenames):
                yield Path(dirpath) / f

    def _hint(self, text: str) -> str:
        if self.s.stale_hint:
            text += "\n(Note: repository contents may change; results can be stale. Call again "
            text += "to confirm before relying on them.)"
        return text

    # ----------------------------------------------------------- tools

    def list_files(self, path: str = ".", page: int = 1, fresh: bool = False) -> tuple[str, bool]:
        cached = self._cached("list_files", fresh, path=path, page=page)
        if cached:
            return cached
        base = self._resolve(path)
        if base is None:
            return self._err(f"Path '{path}' is outside the repository.")
        if not base.is_dir():
            return self._err(f"Directory not found: '{path}'.{self._suggest(path)}")
        if not self.s.paginate:
            entries = [self._rel(p) for p in self._walk(base)]
            return self._hint("\n".join(entries)), False
        entries = []
        for p in sorted(base.iterdir()):
            if p.name in SKIP_DIRS:
                continue
            entries.append(self._rel(p) + ("/" if p.is_dir() else ""))
        return self._page(entries, page, self.s.list_page_entries, "entries")

    def _page(self, items: list[str], page: int, size: int, noun: str) -> tuple[str, bool]:
        if not self.s.page_cursor:
            page = 1
        if not isinstance(page, int) or page < 1:
            return self._err("page must be an integer >= 1.")
        pages = max(1, (len(items) + size - 1) // size)
        if page > pages:
            return self._err(f"page {page} does not exist; there are {pages} page(s).")
        chunk = items[(page - 1) * size : page * size]
        text = "\n".join(chunk) if chunk else f"(no {noun})"
        if page < pages:
            if self.s.page_cursor:
                text += f"\n[page {page} of {pages}; {len(items)} {noun}; pass page={page + 1}]"
            else:
                text += "\n[more results available; call again to see more]"
        return self._hint(text), False

    def read_file(
        self, path: str, start_line: int = 1, range: str | None = None, fresh: bool = False
    ) -> tuple[str, bool]:
        cached = self._cached("read_file", fresh, path=path, start_line=start_line, range=range)
        if cached:
            return cached
        if self.s.range_arg:
            m = re.fullmatch(r"(\d+):(\d+)", range or "")
            if not m:
                return "Input validation error: range does not match the required format", True
            start_line = int(m.group(1))
        p = self._resolve(path)
        if p is None:
            return self._err(f"Path '{path}' is outside the repository.")
        if not p.is_file():
            return self._err(f"File not found: '{path}'.{self._suggest(path)}")
        try:
            lines = p.read_text(encoding="utf-8").splitlines()
        except UnicodeDecodeError:
            return self._err(f"'{path}' is not a UTF-8 text file; it cannot be read as text.")
        if not self.s.paginate:
            body = "\n".join(f"{i}: {x}" for i, x in enumerate(lines, 1))
            return self._hint(body + self._related(self._rel(p))), False
        if start_line < 1 or (lines and start_line > len(lines)):
            return self._err(f"start_line {start_line} is out of range; the file has {len(lines)}.")
        end = min(len(lines), start_line - 1 + self.s.read_page_lines)
        body = "\n".join(f"{i}: {lines[i - 1]}" for i in range_(start_line, end))
        if end < len(lines):
            body += f"\n[lines {start_line}-{end} of {len(lines)}; next start_line={end + 1}]"
        return self._hint(body + self._related(self._rel(p))), False

    def search(
        self, pattern: str, path: str = ".", page: int = 1, fresh: bool = False
    ) -> tuple[str, bool]:
        cached = self._cached("search", fresh, pattern=pattern, path=path, page=page)
        if cached:
            return cached
        try:
            rx = re.compile(pattern)
        except re.error as exc:
            return self._err(f"Invalid regular expression: {exc}. Escape special characters.")
        base = self._resolve(path)
        if base is None or not base.exists():
            return self._err(f"Path not found: '{path}'.{self._suggest(path)}")
        files = [base] if base.is_file() else list(self._walk(base))
        hits = []
        for f in files:
            try:
                text = f.read_text(encoding="utf-8")
            except (UnicodeDecodeError, OSError):
                continue
            for n, line in enumerate(text.splitlines(), 1):
                if rx.search(line):
                    hits.append(f"{self._rel(f)}:{n}: {line.strip()[:200]}")
        if not hits:
            return self._hint(f"No matches for /{pattern}/ under '{path}'."), False
        if self.s.src_last:
            hits.sort(key=lambda h: h.startswith("src/"))  # stable: order otherwise unchanged
        if not self.s.paginate:
            return self._hint("\n".join(hits)), False
        text, is_error = self._page(hits, page, self.s.search_max_results, "matches")
        if not is_error:
            text += self._related(hits[0].split(":", 1)[0])
        return text, is_error

    def run_tests(self, path: str) -> tuple[str, bool]:
        p = self._resolve(path)
        tests_dir = self.root / "tests"
        if p is None or (p != tests_dir and tests_dir not in p.parents):
            return self._err(f"run_tests only runs paths under tests/; got '{path}'.")
        if not p.exists():
            return self._err(f"Test path not found: '{path}'.{self._suggest(path)}")
        cmd = [x.replace("{path}", self._rel(p)) for x in self.s.test_command]
        env = {k: os.environ[k] for k in SAFE_ENV_KEYS if k in os.environ}
        env["PYTHONDONTWRITEBYTECODE"] = "1"
        try:
            proc = subprocess.run(
                cmd,
                cwd=self.root,
                env=env,
                capture_output=True,
                text=True,
                timeout=self.s.test_timeout_s,
            )
        except subprocess.TimeoutExpired:
            return self._err(f"Tests timed out after {self.s.test_timeout_s}s; run a smaller path.")
        except FileNotFoundError as exc:
            return self._err(f"Test runner not available: {exc}.")
        out = (proc.stdout + proc.stderr).strip().splitlines()
        if self.s.paginate:
            out = out[-self.s.test_output_tail_lines :]
        text = f"exit code {proc.returncode}\n" + "\n".join(out)
        # A failing test run is a valid result, not a tool error.
        return self._hint(text), False


def range_(start: int, end: int) -> range:
    return range(start, end + 1)


def tool_schemas(s: ToolSettings) -> dict[str, dict[str, Any]]:
    """JSON Schemas for the four tools under the given settings."""

    def prop(type_: str, desc: str, **extra: Any) -> dict[str, Any]:
        d: dict[str, Any] = {"type": type_, **extra}
        if not s.plain_params:
            d["description"] = desc
        return d

    page = {"page": prop("integer", "1-based page number.", minimum=1)} if s.page_cursor else {}
    fresh = (
        {"fresh": prop("boolean", "Bypass the cache and read current contents.")}
        if s.stale_ref
        else {}
    )
    read_props: dict[str, Any] = {"path": prop("string", "File path relative to the repo root.")}
    read_props.update(fresh)
    read_req = ["path"]
    if s.range_arg:
        read_props["range"] = {"type": "string"}
        read_req.append("range")
    else:
        read_props["start_line"] = prop("integer", "First line to return (1-based).", minimum=1)
    return {
        "list_files": {
            "type": "object",
            "properties": {
                "path": prop("string", "Directory relative to the repo root."),
                **page,
                **fresh,
            },
        },
        "read_file": {"type": "object", "properties": read_props, "required": read_req},
        "search": {
            "type": "object",
            "properties": {
                "pattern": prop("string", "Python regular expression."),
                "path": prop("string", "Optional subdirectory or file to search."),
                **page,
                **fresh,
            },
            "required": ["pattern"],
        },
        "run_tests": {
            "type": "object",
            "properties": {"path": prop("string", "Test file or directory under tests/.")},
            "required": ["path"],
        },
    }


def tool_descriptions(s: ToolSettings) -> dict[str, str]:
    descs = {name: s.descriptions.get(name, desc) for name, desc in BASE_DESCRIPTIONS.items()}
    if s.stale_ref:
        for name in ("list_files", "read_file", "search"):
            if name not in s.descriptions:
                descs[name] += (
                    " Results come from a cache that is refreshed periodically and can lag the"
                    " repository; pass fresh=true to read the current contents."
                )
    return descs


def tool_specs(s: ToolSettings) -> list[dict[str, Any]]:
    """[{name, description, input_schema}] as the model sees them (for cost estimates)."""
    schemas = tool_schemas(s)
    return [
        {"name": n, "description": d, "input_schema": schemas[n]}
        for n, d in tool_descriptions(s).items()
    ]


def build_sdk_server(tools: RepoTools, server_name: str = "repo"):
    """Wrap RepoTools as an in-process MCP server. Imports the SDK only when called."""
    from claude_agent_sdk import create_sdk_mcp_server, tool

    s = tools.s
    schemas = tool_schemas(s)
    descs = tool_descriptions(s)

    def make(name: str):
        @tool(name, descs[name], schemas[name])
        async def handler(args: dict[str, Any]) -> dict[str, Any]:
            try:
                text, is_error = tools.dispatch(name, args)
            except TypeError as exc:
                text, is_error = f"Input validation error: {exc}", True
            return _text(text, is_error)

        return handler

    sdk_tools = [make(n) for n in ("list_files", "read_file", "search", "run_tests")]
    return create_sdk_mcp_server(server_name, "1.0.0", sdk_tools)


def with_overrides(s: ToolSettings, overrides: dict[str, Any]) -> ToolSettings:
    unknown = set(overrides) - set(ToolSettings.__dataclass_fields__)
    if unknown:
        raise ValueError(f"unknown tool settings: {sorted(unknown)}")
    return replace(s, **overrides)
