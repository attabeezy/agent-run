"""Re-apply the current redactor to committed traces in place (redaction only).

Each line's raw JSON text is passed through redact_text, so only matched substrings change;
every other byte stays the same. The script checks the result parses and equals redact()
applied to the parsed line. Usage: uv run python scripts/reredact_traces.py FILE...
"""

import json
import sys
from pathlib import Path

from doctor.record import redact, redact_text


def main(paths: list[str]) -> int:
    home = str(Path.home())
    for p in map(Path, paths):
        old = p.read_text(encoding="utf-8").split("\n")
        new = [redact_text(line, home) for line in old]
        for a, b in zip(old, new, strict=True):
            if a.strip():
                assert json.loads(b) == redact(json.loads(a), home), p
        changed = sum(a != b for a, b in zip(old, new, strict=True))
        p.write_text("\n".join(new), encoding="utf-8")
        print(f"{p}: {changed} lines changed")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
