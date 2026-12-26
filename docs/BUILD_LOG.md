# Build log

Dated history of this project, condensed from the lead's coordination board. Test counts were checked by the lead by exit code before each push. Spend figures come from `ledger.csv`. Commit IDs are current (see "Reading the commit history" in [PROCESS.md](PROCESS.md)).

## 2026-12-23: setup and first build

- Skeleton committed (dd824d3) with a passing test. Repository created private.
- Offline build: recorder, normalizer, detectors D1, D2, D3, D5, D6, D9, report, demo on a labelled fixture. 99 tests passed.
- A real data defect found in the subject, ibn-llm at f425ea5: `data/ibnbench/FlowConflict-ODL.csv` hashes differently from the hash pinned in `src/dataset.py`, so 3 of its tests fail. Not a line-ending artefact. Kept as task t14, an unplanted real failure. The subject was not modified.
- Probe: 5 Haiku runs, 5 of 5 passed, $0.003974, median 3 turns, no detector findings on clean runs. Two bugs found from the real traces and fixed: per-message `output_tokens` are streaming snapshots, and `ResultMessage.usage` leaves out about 1,240 input tokens that `model_usage` includes (60d0957).
- Released by the lead: Haiku baseline (39 runs) and fault study v1 (312 runs), expected about $0.77, hard stop $1.50.

## 2026-12-23: first review (at c6c43e2)

- Fine: clean clone 248 passed; probe and baseline (39 of 39, $0.026968) reproduce exactly; usage dedupe holds on 44 real traces; tasks committed before the first live run and never edited; held-out tasks never run.
- High findings: a flag mixed development tasks into a held-out study; fault scoring ignored per-run label rules; F2 and F5 recall was partly true by construction; D5 had never seen a real SDK validation error.
- Medium and low: D9 flagged honest "not found" answers and was suppressed by hedge words; waste was undercounted; stale docs; a turn-unit mismatch; grader loose spots. All fixed with tests.

## 2026-12-24: baseline and fault study v1

- Baseline 39 of 39 (a ceiling). Fault study v1: 312 runs, all passed; recall 21 of 312 run-level, 21 of 237 rule-level; 2 of 8 faults detected; 0 false alarms on 39 clean runs. Most planted faults did not change Haiku's behaviour.
- Found in real runs: Claude Code persists tool results above about 50 KB and shows a 2 KB preview headed by a changing path. D1 and D3 were fixed; the rescore is kept as a labelled post-hoc file.
- First real SDK validation error recorded: `Input validation error: 'path' is a required property`. D5 matched it.
- 1202 tests passed; ledger $0.260157. Pushed 839dbe3.
- Released, with a $1.00 stop: harder tasks, fault study v2 with labels committed first, the live model reviewer, Eval B.

## 2026-12-24: stopped by the owner

- All work stopped on request mid-batch. Fault study v2 had finished G1 to G3; a partial G4 was booked in the ledger and discarded.

## 2026-12-25: resumed

- Harder tasks: 15 of 15 on Haiku ($0.010887); the ceiling persists.
- Fault study v2: only G1 (stale cache unless `fresh=true`) changed outcomes, 46 of 54, and D9 fired on all 8 failures. G2 and G4 had no effect. G3 was exposed in 10 runs; D2 fired on 6, but retrying unchanged was correct, so D2's advice is wrong there. Precision 14 of 14; 0 findings on 54 clean runs.
- Live reviewer (Haiku, 34 flagged spans, checked by the builder agent): cause correct 14 of 34 with tool descriptions only, 24 of 34 once input schemas were included.
- Eval B (G1 against a one-sentence tool-description fix, 18 tasks x 3, Haiku): 45 to 54 of 54, D9 findings 9 to 0, mean cost per run $0.000979 to $0.000791, max turns 9 to 5, no regressions.
- 2241 tests passed; ledger $0.578106. Pushed def0d36.

## 2026-12-25: held-out run and documentation

- The single held-out run, `claude-sonnet-5-5`, 5 tasks x 3: baseline 15 of 15, G1 13 of 15, fixed 15 of 15, no regressions. The fix costs about 8% more than baseline. Unplanted finding: Sonnet passed a non-existent `end_line` argument on 12 runs, caught by D5. New spend $0.590839.
- CASES.md, PATTERNS.md, README and WALKTHROUGH written. The Skill was tested offline only.
- Two intermediate commits (f76c6d4, 370641f) had failing tests, because a test assumed every recorded trace was Haiku; fixed in 46b5925. 2376 tests passed; ledger $1.168946.

## 2026-12-25: release check

- Pass: clean clone from GitHub, 2376 tests passed, every pass count regraded from raw traces, both fault studies rescored exactly, costs match the ledger.
- Fixed after the check: the redactor missed Claude Code's dash-encoded project folder path, which put a local username in 6 committed traces (redactor fixed with a test, the 6 files re-redacted); `end_line` count corrected from 9 to 8 of 15 G1 runs; case studies (b) and (c) labelled for what they are; stale ARCHITECTURE; MIT LICENSE added; estimate cache-read prices made per model. 2379 tests passed, 3 of 3 clean clones passed.
- History rewritten to remove the username and the owner's first name from old files, force-pushed, and the repository made public.

## Final spend

Ledger total $1.168946 Anthropic of a $9 cap. No OpenRouter use.
