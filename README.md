# agent-run

Point it at your Claude Agent SDK agent's recorded runs. It tells you what is going wrong, what to change, and whether the change worked.

## Results

Agent: `repo_qa` (Claude Agent SDK, four read-only tools) answering questions about the
ibn-llm repository @ f425ea5. Every row is a real run; sources are under `results/`.

| study | model | date | runs | pass | detector findings | cost | source |
| --- | --- | --- | --- | --- | --- | --- | --- |
| probe (baseline, 5 tasks x 1) | claude-haiku-5-5 | 2026-12-23 | 5 | 5 of 5 | none | $0.003974 | `results/probe-5/` |
| baseline (13 dev tasks x 3) | claude-haiku-5-5 | 2026-12-23 | 39 | 39 of 39 | none | $0.026968 | `results/baseline-sweep/` |
| harder dev tasks (5 tasks x 3, added after the ceiling) | claude-haiku-5-5 | 2026-12-24 | 15 | 15 of 15 | none | $0.010887 | `results/harder-tasks/` |
| fault study v1 (8 planted faults x 13 tasks x 3) | claude-haiku-5-5 | 2026-12-23/24 | 312 | 312 of 312 | 21 of 312 runs detected; 2 of 8 faults | $0.228699 | `results/fault-study/fault-study.md` |
| fault study v2 (4 planted faults x 18 tasks x 3) | claude-haiku-5-5 | 2026-12-24/25 | 216 | 208 of 216 | 14 of 84 exposed runs detected; 2 of 4 faults | $0.167768 | `results/fault-study-v2/fault-study-v2.md` |
| real SDK validation error check (D5) | claude-haiku-5-5 | 2026-12-24 | 1 | - | D5 matched | $0.000517 | `results/d5-probe/` |
| model reviewer on 34 flagged spans, 2 passes | claude-haiku-5-5 | 2026-12-25 | 68 calls | - | rule verdict correct 29 of 34 per pass | $0.025562 | `results/review-live*/` |
| Eval B: G1 vs revised descriptions (18 dev tasks x 3) | claude-haiku-5-5 | 2026-12-25 | 108 | 45 vs 54 of 54 | D9: 9 vs 0 | $0.095587 | `results/eval-b/compare.md` |
| held-out final: baseline, G1, revised (5 tasks x 3 each) | claude-sonnet-5-5 | 2026-12-25 | 45 | 15, 13, 15 of 15 | D5: 4, 9, 0 | $0.590839 | `results/held-out-final/` |

What the numbers say:
- **Detectors:** precision was 14 of 14 in v2. For v1 it is 27 of 41 strict (40 of 41
  lenient) with the current detectors
  (`results/fault-study/fault-study-posthoc-persisted.md`, commit eea347b). The primary
  score taken before the persisted-output fix was 21 of 34 (`fault-study.md`, commit
  91a8e09). There were 0 findings on
  54 clean Haiku baseline runs (v1 used 39 of them; v2 adds the 15 harder-task runs).
- **Recall is low, mostly because the faults did not change what Haiku did.** In v1 every
  faulty run passed. In v2 only G1 changed outcomes. G1 serves files from an older revision
  of the target unless the call passes `fresh=true`. 8 of 54 runs answered with the stale
  value, and D9 flagged all 8.
- **Eval B:** a one-sentence tool-description fix for that pattern took the dev set from 45
  to 54 of 54, with no task regressing.
  - On the held-out tasks, run once on Sonnet, it went from 13 to 15 of 15. The gain was on
    t06 and no task regressed.
  - Mean cost per run fell: $0.017496 to $0.011361 on the held-out run, and $0.000979 to
    $0.000791 on the dev set.
  - Cached-tool calls that passed `fresh=true` went from 50 of 139 to 95 of 95 on the dev
    set, and from 11 of 47 to 22 of 22 on the held-out run (`results/derived-facts/`).
- **An unplanted pattern:** on the held-out run, D5 caught Sonnet passing arguments that
  read_file does not have. D5 fired on 4, 9 and 0 runs in the baseline, G1 and revised arms.
  In 12 of those 13 runs the argument was `end_line` (4 baseline, 8 G1). The ninth G1 run
  passed `"r": "x"` (`results/derived-facts/`). D5 caught it; no fix was tested.
- **Reviewer:** the model reviewer's stated cause was correct on 14 of 34 spans. It was
  correct on 24 of 34 once tool input schemas were added to its request. This was checked
  by the builder agent, not a human.

Details: docs/CASES.md (case studies), docs/PATTERNS.md (pattern catalogue with
evidence counts), ledger.csv (every dollar; $1.168946 total).

## Quick start

Requires [uv](https://docs.astral.sh/uv/) (it installs Python 3.11+ and the pinned
dependencies).

    git clone <repo-url> agent-run && cd agent-run
    uv sync
    uv run doctor demo             # offline: analyses a real recorded trace from results/probe-5
    uv run doctor demo --fixture   # offline: hand-written FIXTURE trace that triggers five detectors
    uv run pytest -q               # offline, no API key needed
    uv run doctor analyse results/eval-b/raw   # offline: writes doctor-out/raw/report.md

Offline compare on committed traces, one directory per arm:

    mkdir -p doctor-out/g1 doctor-out/g1r
    cp results/eval-b/raw/*-G1_stale_cache_unless_fresh-*.jsonl doctor-out/g1/
    cp results/eval-b/raw/*-G1R_fresh_guidance-*.jsonl doctor-out/g1r/
    uv run doctor compare doctor-out/g1 doctor-out/g1r --out doctor-out/compare

After a live `doctor eval`, compare its arms directly:
`uv run doctor compare runs/<study>/baseline runs/<study>/<revised>`. Rescoring fault study
v2 (`doctor score-faults --labels evals/faults_v2 ...`) needs the target checkout at
`../_subjects/ibn-llm` at commit f425ea5, because the G1 label rule replays calls against it
and its 77a56d3 revision.

Live runs cost money. Copy `.env.example` to `.env` and add `ANTHROPIC_API_KEY`. `record`,
`eval` and `review` print a plan and an upper bound on spend, and make API calls only with
`--live`. Spend guards stop a sweep on a ledger total (`--stop-at-usd`) or a projection
after the first N runs (`--abort-after-runs`). The held-out tasks run only with
`--split held-out`. `scripts/clean_clone_check.sh 3` is the release gate (fresh clone,
locked install, tests, lint).

## How it works

    claude_agent_sdk.query() --> record.py: JSONL trace, secrets and home path redacted
      --> normalize.py: Steps (calls, results, turns) and one Run (outcome, billed tokens, cost)
      --> detectors.py: D1 D2 D3 D5 D6 D9 as plain-Python rules, thresholds as constants
      --> report.py: report.md and findings.json, failed runs first, waste ranked by tokens
      --> review.py (optional, paid): Claude reads only the flagged span, structured verdict
    doctor eval: configs x tasks x reps under spend guards --> compare.md (gains, regressions)
    doctor score-faults: detectors vs planted faults with labels fixed before the runs

How it differs from Anthropic's tools:
- **claude-api skill (`cost-optimize`, `harness-audit`):** reviews source code and
  configuration for known cost and harness issues.
- **skill-creator:** benchmarks Skills.
- **This tool** starts from recorded runs instead. It names a pattern with the turns and
  file paths that show it, proposes one change, and re-runs the same tasks with and without
  the change to check whether it helped. Every judgement it makes comes from rules; the
  model only explains spans the rules flagged.

docs/ARCHITECTURE.md and docs/WALKTHROUGH.md have the details.

## Limitations

- **Haiku was mostly unaffected by the planted faults.** v1 detected 21 of 312 runs, and
  every faulty run passed. In v2, 2 of 4 faults were detected, and only G1 changed
  outcomes. G2 and G4 left Haiku untouched; G3 was reached by only 10 runs. Low recall says
  more about the faults than about the detectors.
- **Eval B fixes a planted fault, not one found in the wild.** The fix tells the agent to
  always bypass the cache, which gives up whatever the cache saved. Against the unfaulted
  baseline on the held-out tasks it passed the same 15 of 15 at a higher mean cost
  ($0.011361 vs $0.010532 per run).
- **No human has checked the model reviewer's verdicts.** The spec asks for a human check
  of 20 model-grader verdicts; that has not been done. The builder agent (Claude) checked
  all 34 against the spans (`results/review-live*/builder-check.json`).
- **D2's advice is wrong on transient errors.** On G3 the error said to retry the same
  request, so an unchanged retry was correct. D2 still fired on 6 of the 10 exposed runs
  and recommended changing the call.
- **D4, D7, D8 and D10 are not implemented.** F1 (vague descriptions, labelled D4) is an
  expected miss. Over-exploration (G4) and stale data (G1) have no direct detector; G1 shows
  only through D9 on wrong answers, and D9 does not flag honest "not found" failures.
- **D6 has fired only on fixtures.** No real run looped or hit a turn or budget limit.
- **Recall on F2 and F5 is partly true by construction.** The F2 label rule equals the D3
  threshold, and the planted F5 error text matches D5's pattern.
- **Only one full case with an agent-side fix.** docs/CASES.md has one case that runs from
  symptom to fix to outcome (G1). The hash-mismatch case is a negative case: the agent was
  right and the doctor correctly reported nothing. The schema case's fix is on the reviewer
  side. There is no third agent-side case without new runs.
- **Small samples, one agent, one target repo.** Tasks are mostly too easy: the baseline
  passed 39 of 39 and the harder tasks 15 of 15. The held-out run is 15 runs per arm on
  Sonnet only, so there is no Haiku comparison on those tasks.
- **Waste estimates assume 4 characters per token.**
- **The Skill (`skills/agent-run-doctor/SKILL.md`) was tested only offline.** Its commands
  were run in order on recorded runs: analyse, review dry run, eval dry run, compare, record
  dry run. Whether Claude Code loads and triggers it from its description, and its live
  steps, were not tested.
- **The held-out run's projection line was lost** to a `tail` in the command. The guard ran
  and did not abort. The value reconstructed from the recorded costs of the first 10 runs
  (`results/derived-facts/`) is $0.4946 of projected new spend; the actual was $0.590839.

## More

- docs/CASES.md: stale cache to fix to held-out result; the real hash mismatch in the
  target (negative case); a schema error and a reviewer-side fix.
- docs/PATTERNS.md: D1 to D10, rules, thresholds, fixes and evidence counts.
- docs/WALKTHROUGH.md: design decisions, what the runs showed, bugs found and fixed.
- docs/ARCHITECTURE.md and docs/COST_ESTIMATE.md.
- evals/faults/README.md and evals/faults_v2/README.md: planted faults, labels written
  before any run (v2 designed after seeing v1).
- ledger.csv: every dollar spent producing these results.
- LICENSE: MIT.
