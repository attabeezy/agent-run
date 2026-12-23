"""Write the hand-written FIXTURE traces from traces.py to tests/fixtures/traces/*.jsonl."""

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from fixtures.traces import ALL  # noqa: E402


def render(lines: list[dict]) -> str:
    return "".join(json.dumps(x) + "\n" for x in lines)


def main() -> None:
    out = HERE / "traces"
    out.mkdir(exist_ok=True)
    for name, fn in ALL.items():
        (out / f"{name}.jsonl").write_text(render(fn()))
    print(f"wrote {len(ALL)} fixture traces to {out}")


if __name__ == "__main__":
    main()
