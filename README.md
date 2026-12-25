# agent-run

Point it at your agent's runs. It tells you what is going wrong, what to change, and whether the change worked.

Status: under construction. Eval B has run on the dev set; the held-out final run has not.

## Results

All runs: `repo_qa` agent on `claude-haiku-5-5`, target repo ibn-llm @ f425ea5, 2026-12-23 to 25.

| study | runs | pass | detector findings | cost | source |
| --- | --- | --- | --- | --- | --- |
| probe-5 (baseline, 5 tasks x 1) | 5 | 5 of 5 | none | $0.003974 | `results/probe-5/` |
| baseline sweep (13 dev tasks x 3) | 39 | 39 of 39 | none (0 false alarms) | $0.026968 | `results/baseline-sweep/` |
| fault study (8 planted faults x 13 tasks x 3) | 312 | 312 of 312 | 21 of 312 runs detected (7%); 2 of 8 faults | $0.228699 | `results/fault-study/fault-study.md` |
| real SDK validation error check (D5) | 1 | - | D5 matched | $0.000517 | `results/d5-probe/` |
| harder dev tasks (5 tasks x 3, added 2026-12-24) | 15 | 15 of 15 | none | $0.010887 | `results/harder-tasks/` |
| fault study v2 (4 faults x 18 dev tasks x 3) | 216 | 208 of 216 | rule level 14 of 84 runs detected; 2 of 4 faults | $0.167768 (+$0.018146 for a G4 partial interrupted by a stop and discarded) | `results/fault-study-v2/fault-study-v2.md` |
| live model reviewer (34 flagged spans, 2 passes) | 68 calls | - | flag verdict correct 29 of 34 each pass | $0.025562 | `results/review-live*/` |
| Eval B: G1 vs revised descriptions (18 dev tasks x 3) | 108 | 45 vs 54 of 54 | D9 9 vs 0 | $0.095587 | `results/eval-b/compare.md` |
| held-out final (Sonnet) | | not run | | | |

Fault study detail: precision 21 of 34 findings (62%) strict, 34 of 34 lenient, 0
findings on 39 clean runs. Most planted faults did not change Haiku's behaviour on these
tasks (every faulty run passed), so low recall mostly reflects "nothing to detect". F2 and
F5 recall is partly true by construction (see limitations). A post-hoc rescore after a
harness-related detector fix is in `results/fault-study/fault-study-posthoc-persisted.md`.

Fault study v2 was designed after seeing v1, with faults meant to act on every run
(`evals/faults_v2/README.md`; labels and per-run rules committed before any v2 run). Only
G1 changed Haiku's outcomes: serving files from an older revision unless the call passes
`fresh=true` made 8 of 54 runs answer with the stale value, and D9 flagged all 8. G2 (small
pages, answer not on page 1) and G4 (a "Related files" footer with no stop rule) left Haiku
unaffected: 54 of 54 passed with no findings, and no G4 run over-explored by the label
rule. G3 (every third call fails with a transient 503) was reached by only 10 runs. D2
fired on 6 of them, but retrying unchanged was the right move, so D2's advice is wrong
there. Precision was 14 of 14, with 0 findings on 54 clean runs.

Eval B targets the G1 pattern, the most common v2 pattern with an agent-side fix. The
revised config only adds one sentence to three tool descriptions, telling the agent to pass
`fresh=true` on calls whose result it will use. Arms were run back to back:
- G1: 45 of 54.
- Revised: 54 of 54. Gains on h03, h04 and t04, the three tasks whose answer differs in the
  old revision. No task regressed.
- Mean cost per run fell from $0.000979 to $0.000791, and max turns from 9 to 5.
This shows a fix for a planted fault, not for a failure seen in the wild. The fix also
gives up whatever the cache saved.

Model reviewer, run live on Haiku over 34 flagged spans (v1 F2/F5 and v2 G1/G3):
- Its agree/disagree verdict on the rule was correct on 29 of 34.
- First pass: its stated cause was correct on 14, partly correct on 15 and wrong on 5. It
  saw tool descriptions but not schemas, so it misread F5's undocumented `range` argument.
- Second pass, with input schemas added to the request: 24 correct, 7 partly correct,
  3 wrong.
- It never attributed most G1 failures to the stale cache; it blamed partial reads instead.
These verdicts were checked by the builder agent, not a human
(`results/review-live*/builder-check.json`).

## Quick start

    uv sync
    uv run doctor demo             # offline, analyses a real recorded trace from results/probe-5
    uv run doctor demo --fixture   # hand-written FIXTURE trace that triggers five detectors
    uv run pytest -q
    uv run doctor analyse runs/<sweep>          # writes doctor-out/<sweep>/report.md
    uv run doctor record --agent repo_qa --tasks evals/tasks.jsonl   # dry run, no API calls
    uv run doctor eval --study s --configs baseline,F2_unpaginated_results   # dry run
    uv run doctor compare runs/s/baseline runs/s/F2_unpaginated_results
    uv run doctor score-faults                  # Eval A from runs/fault-study
    uv run doctor review runs/<sweep>           # model review of flagged spans, dry run

`record`, `eval` and `review` make no API call unless `--live` is given. Final runs use
`--split held-out`, which runs only the 5 held-out tasks.

## How it works

    query() --> record.py (JSONL, redacted) --> normalize.py (Steps, Run)
        --> detectors.py (D1 D2 D3 D5 D6 D9, plain Python) --> report.md / findings.json
        --> review.py (optional: Claude reads only flagged spans, structured output)
    eval runner (doctor eval) --> compare.md (baseline vs revised), score-faults (Eval A)

Anthropic's claude-api skill (`cost-optimize`, `harness-audit`) audits source code and
configuration, and skill-creator benchmarks Skills. This tool starts from recorded runs,
names a pattern with the turns that show it, and re-runs the tasks to check a fix. Details
are in docs/ARCHITECTURE.md and docs/WALKTHROUGH.md.

## Limitations

- The tasks are too easy for Haiku. The baseline passed 39 of 39. Five harder dev tasks
  were merged on 2026-12-24 after that ceiling, and they passed 15 of 15. Eval B therefore
  uses a planted fault (G1) to create headroom.
- Planted faults mostly did not take effect on Haiku. Recall of 21 of 312 runs says more
  about the faults than about the detectors. F3 was never exposed (no run hit an error).
- F2 and F5 recall is partly true by construction. The F2 label rule equals the D3
  threshold, and the planted F5 error text is what D5 matches. The more meaningful
  evidence is 0 false alarms on 39 clean runs, the other faults, and the unplanted real
  failure in the target repo: the committed FlowConflict-ODL.csv does not match its pinned
  hash (task t14).
- D4, D7, D8 and D10 are not implemented, so F1 (vague descriptions, labelled D4) is an
  expected miss.
- Waste estimates assume 4 characters per token and count a wasted result once.
- One agent, one target repo, one model (Haiku) so far. Sonnet figures are projections.
- The model reviewer has run live on 34 spans. Its verdicts were checked by the builder
  agent (Claude), not a human. The spec's human check of 20 model-grader verdicts has not
  been done.
- v2 G1 and G4 have no direct detector. G1 is caught only through its outcome (D9), and
  over-exploration is not measured by any detector.
- probe-5 ran before f8b8771 (pinned run_tests dependencies, per-model budgets). Its
  baseline prompt and tools are the same.

## More

- docs/WALKTHROUGH.md: design decisions, what the runs showed, bugs found and fixed.
- docs/ARCHITECTURE.md: pipeline, decisions, comparison with Anthropic tools.
- docs/COST_ESTIMATE.md: measured cost per run and projected sweep costs.
- evals/faults/README.md: planted faults and their expected labels (written before any run).
- evals/faults_v2/README.md: fault study v2, designed after v1, labels written before any v2 run.
- scripts/clean_clone_check.sh: release gate (fresh clone, locked sync, tests, lint).
- ledger.csv: every dollar spent.
