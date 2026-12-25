# Failure-pattern catalogue

The ten patterns come from the project spec. Six are implemented as plain-Python rules in
`src/doctor/detectors.py`; thresholds are constants in that file. Evidence counts are
findings on the real recorded runs committed under `results/*/raw` (741 traces as of
2026-12-25; Haiku except the 45 held-out runs on Sonnet), counted with `run_detectors`.
Hand-written fixtures under `tests/fixtures/` are not counted.

| id | pattern | implemented | rule and threshold | typical fix | real-run evidence |
| --- | --- | --- | --- | --- | --- |
| D1 | Repeated identical call | yes | Same tool and canonical args hash at least twice with the same result (result hash, or the persisted-preview body when Claude Code saved the result to disk). Parallel calls in one turn are ignored; repeats after an error are left to D2; a D1 inside a D6 loop is dropped. | Say results persist; cache in the tool; return large results inline or paged | 1 finding, 1 run (v1 F2: repeat of a call whose result was persisted with only a 2 KB preview) |
| D2 | Retry without change | yes | A tool error followed by the next call to the same tool with the same args hash (calls in the same turn are excluded). | Errors that name the bad argument and a valid alternative | 19 findings, 19 runs (v1 F5: 13; v2 G3: 6). On G3 the error was transient and said to retry, so the retry was correct and D2's advice is wrong |
| D3 | Oversized result | yes | Result above 20,000 characters (`D3_MAX_RESULT_CHARS`). Results persisted by Claude Code count as waste 0 at severity medium, since the model saw only a preview. | Paginate, filter, cap by characters | 9 findings, 3 runs (all v1 F2, unpaginated results) |
| D4 | Wrong tool first | no | (spec) call fails or is unused, then a different tool succeeds | Rewrite tool descriptions | not implemented; v1 F1 (vague descriptions) was labelled D4 and is an expected miss |
| D5 | Invalid arguments | yes | Tool error whose text matches `D5_PATTERN` (schema and validation wording, including the SDK's own `Input validation error: ... is a required property`). | Tighter schema plus one example; errors that state the format | 32 findings, 32 runs. v1 F5: 18, partly by construction because the planted error text matches the pattern. d5-probe: 1 real SDK validation error. Held-out Sonnet: 13 runs (4 of 15 baseline, 9 of 15 G1, 0 of 15 revised), unplanted: Sonnet passed arguments read_file does not have, `end_line` in 12 runs (4 baseline, 8 G1) and `"r": "x"` in one G1 run (`results/derived-facts/`); 12 of the 13 runs passed |
| D6 | Loop, or run ended on a limit | yes | (a) an exact cycle of call signatures with period 1 to 4 repeated at least 3 times in a row; (b) the run ended with `error_max_turns` or `error_max_budget_usd` (the last 6 calls are cited). | Explicit stop condition; lower max_turns | 0 on real runs; fired only on fixtures. v1 F4 and v2 G2/G4 targeted it and no run looped or hit a limit |
| D7 | Unused results | no | (spec) result never referenced later, judged by the model reviewer | Remove the call or clarify the goal | not implemented |
| D8 | Cache misses | no | (spec) low cache reads across similar runs | Keep the prompt prefix stable | not implemented; measured cache behaviour is in docs/COST_ESTIMATE.md |
| D9 | Premature finish | yes | Graded fail on a success result subtype, judged from the final ANSWER line; an answer that hedges or says "not found" counts as honest, not premature. Needs a grader. | Require verification; allow "not found"; fix what fed the wrong value | 17 findings, 17 runs (v2 G1: 8; Eval B G1 arm: 9). Every one was a stale-cache answer. The 2 held-out G1 failures answered "not found" and were correctly not flagged |
| D10 | Over-powered model | no | (spec) simple tasks pass equally on a smaller model | Change model or effort | not implemented; the held-out tasks ran only on Sonnet, so there is no same-task Haiku comparison |

Notes:
- Severity: estimated wasted tokens of at least 5,000 is high, at least 1,000 medium
  (`SEVERITY_HIGH`, `SEVERITY_MEDIUM`). Tokens are estimated at 4 characters per token.
- D9 is reported in its own section, apart from waste findings, and counts billed tokens
  from `model_usage`.
- Detector precision and recall against planted faults: `results/fault-study/fault-study.md`
  (v1) and `results/fault-study-v2/fault-study-v2.md` (v2). Clean runs produced 0 findings
  in both (39 and 54 runs).
