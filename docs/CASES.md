# Case studies

Every number and quote below traces to a file under `results/`. Traces are redacted copies
of real runs of the `repo_qa` agent against ibn-llm @ f425ea5. Turn numbers inside a trace
are model turns as the normalizer counts them (one API message id per turn). "SDK turns"
in the outcome figures are `ResultMessage.num_turns`, which is what `compare.md` reports;
the two units can differ by one. Counts not printed by a results table (fresh=true usage,
stale exposure) come from `results/derived-facts/`, produced by `scripts/derived_facts.py`.

There is one full case with an agent-side fix (a). Case (b) is a negative case, and the fix
in case (c) is on the reviewer side. No third agent-side case exists in the results
without new runs.

## (a) Stale cache: D9 finds the symptom, a tool-description fix removes it

**Symptom.** In fault study v2, G1 serves `list_files`, `read_file` and `search` from an
older real revision of the target (ibn-llm @ 77a56d3) unless the call passes `fresh=true`.
The tool descriptions disclose the cache and the flag; the results carry no marker. Haiku
passed 46 of 54 runs (`results/fault-study-v2/G1_stale_cache_unless_fresh.md`). Only 25 of
54 runs ever passed `fresh=true` (`results/derived-facts/`).

**Evidence.** D9 (premature finish) flagged all 8 failures, and the per-run label rule,
written before the runs, found 38 of 54 runs exposed to a cached result that differs from
the current checkout (`results/fault-study-v2/fault-study-v2.md`). Three examples from
`results/fault-study-v2/raw/`:
- `h03-G1_stale_cache_unless_fresh-0`: turn 1 `search SUPPORTED_MATCH_FIELDS`, turn 2
  `read_file src/conflict/rule.py` (no `fresh`), turn 3 `ANSWER: 13`. The expected answer is
  12; the frozenset at 77a56d3 has 13 entries.
- `t04-G1_stale_cache_unless_fresh-0`: turn 2 `read_file src/conflict/detector.py
  start_line 20`, turn 3 `ANSWER: 5`. Expected 6; the old revision lists five conflict
  types.
- `h04-G1_stale_cache_unless_fresh-0`: searches and a read of `src/conflict/detector.py`
  in turns 1 to 3, then `ANSWER: detect_conflict`. Expected `analyze_pair`; at 77a56d3
  `detect_conflict` (line 126) is the caller of `priority_order`.

Every one of the 8 wrong answers equals the value in the stale revision (checked with
`git show 77a56d3:<path>`). The live model reviewer agreed with D9 on most of these spans
but blamed partial reads in most of them rather than the cache
(`results/review-live*/builder-check.json`, checked by the builder agent, not a human).

**Fix.** `evals/configs/G1R_fresh_guidance.json`, written before any run: one sentence
appended to the three cached tools' descriptions ("Results come from a cache that can be
out of date ... Pass fresh=true on every call whose result you will use in your answer").
Nothing else changes.

**Outcome (dev set, Haiku, 18 tasks x 3, arms run back to back;
`results/eval-b/compare.md`).** G1 45 of 54, revised 54 of 54. Gains on h03, h04 and t04
(0 of 3 to 3 of 3 each), the three tasks whose answer differs in the old revision; no task
regressed. D9 findings 9 to 0. Mean cost per run $0.000979 to $0.000791, max SDK turns 9 to 5.
In the revised arm all 95 cached-tool calls passed `fresh=true` (50 of 139 in the G1 arm;
`results/derived-facts/`).

**Held-out final (Sonnet, 5 held-out tasks x 3, run once, frozen configs;
`results/held-out-final/compare.md`).** G1 13 of 15, revised 15 of 15, plain baseline 15
of 15. The gain is on t06 (1 of 3 to 3 of 3); no task regressed. Both G1 failures answered
"not found" for a question whose answer (`UnknownContextError`) does not exist in the stale
copy of `src/conflict/detector.py`; D9 treats "not found" as an honest failure, so it did
not flag them. 12 of 15 G1 runs were exposed to stale content and 0 of 15 revised runs; the
revised arm passed `fresh=true` on 22 of 22 cached-tool calls (11 of 47 in G1;
`results/derived-facts/`). Mean cost per run fell from $0.017496 to $0.011361 and max SDK
turns from 8 to 3. Against the unfaulted
baseline (`results/held-out-final/baseline-vs-G1R/compare.md`), the revised config passed
the same 15 of 15 at a higher mean cost ($0.011361 vs $0.010532 per run).

This is a fix for a planted fault, not for a failure found in the wild, and telling the
agent to always bypass the cache gives up whatever the cache saved.

## (b) Negative case: the unplanted real failure in the target, reported correctly

**Symptom.** At f425ea5 the committed `FlowConflict-ODL.csv` in ibn-llm does not match the
sha256 pinned in `FLOW_CONFLICT_INPUTS`. The recorded runs show two tests failing because
of it: `tests/test_dataset.py::test_load_flow_conflict[ODL]` and
`tests/test_conflict_regression.py::test_every_frozen_pair_has_an_explicit_outcome[ODL]`.
Nobody planted this; it is the target repo's own bug. Tasks h02 (dev) and t14 (held out)
ask about it.

**Evidence.** `results/harder-tasks/raw/h02-baseline-0.jsonl`: in turn 1 it ran
`run_tests tests/test_dataset.py` and `run_tests tests/test_conflict_regression.py` in
parallel, then answered in turn 3: "The error is `ValueError: Frozen input hash mismatch:
FlowConflict-ODL.csv`, raised at `src/dataset.py:69`. ANSWER: 2". Every recorded h02 run
passed: 3 of 3 in harder-tasks, 12 of 12 across the four v2 faults, 6 of 6 in Eval B.

On the held-out task t14 ("For which controller does the parametrized test case
fail?"), Sonnet passed 9 of 9 runs across the three arms with no findings.
`results/held-out-final/raw/t14-baseline-0.jsonl`: turn 1 `run_tests tests/test_dataset.py`,
then in turn 2 it quoted `ValueError: Frozen input hash mismatch: FlowConflict-ODL.csv` and
answered `ODL`, citing `src/dataset.py:69`.

**Fix.** None needed. The agent found and reported the real failure efficiently.

**Outcome.** The doctor correctly reported nothing: no findings on any of the 21 h02 runs or
the 9 t14 runs. The doctor diagnoses the agent, not the repository under test; a real bug
that the agent reports accurately is a passing run. This case shows the absence of false
alarms on a real failure, not a fix.

## (c) Reviewer-side fix: a schema error explained correctly once the reviewer saw schemas

**Symptom.** v1 fault F5 makes `read_file` require a `range` string with no documented
format, while the description still documents `start_line`.
`results/fault-study/raw/t01-F5_undocumented_argument_format-0.jsonl`: turn 2
`read_file {"path": "src/dataset.py", "range": "1-30"}`, turn 3 the identical call, turn 4
`"range": "1"`; each returned `Input validation error: range does not match the required
format`. In turn 5 the agent switched to `search` and the run passed (SDK turns: 6).

**Evidence.** D5 flagged turns 2 to 4 and D2 flagged the unchanged retry in turn 3. Across
v1, D5 fired on 18 F5 runs and D2 on 13 (`results/fault-study/fault-study.md`). F5 recall
on D5 is partly by construction, because the planted error text matches D5's pattern.

**Fix (reviewer side, not agent side).** No agent change was tested for F5. The change was
to the doctor's reviewer: commit 661fe4c sends each run's tool input schemas along with the
descriptions.

**Reviewer, first pass** (`results/review-live/findings.json`, sent tool descriptions
only): "The agent passed an invented 'range' argument ... the tool description documents
start_line". Suggested fix: state that "'range' is not accepted". That is wrong: `range`
was required.

**Reviewer, second pass** (`results/review-live-schemas/findings.json`, input schemas
added to the request): "The read_file schema requires a 'range' string with no stated
format, but the tool description documents a 'start_line' integer". Suggested fix: align
the schema with the description, or add a pattern and example for `range`.

**Outcome (for the reviewer).** Across the 10 F5 verdicts, the stated cause went from partly correct on all
10 to correct on all 10. Over all 34 reviewed spans: cause correct 14 to 24, partly correct
15 to 7, wrong 5 to 3; the reviewer's agree/disagree call on the rule was correct on 29 of
34 in both passes. Two passes cost $0.011327 and $0.014235 on Haiku. These checks were made
by the builder agent (Claude), not a human; no human has reviewed the verdicts.
