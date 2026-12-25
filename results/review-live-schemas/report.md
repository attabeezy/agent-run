# Agent run doctor report

Source: `doctor-out/review-input`. Runs: 23. Findings: 34 (8 failed-run, 26 waste). Estimated wasted tokens: 14,457 deduplicated by turn (15,582 if overlapping findings are summed). Each finding's estimate and method are listed below.

## Runs

| run_id | task | config | model | outcome | turns | cost_usd | input tok | output tok |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| h03-G1_stale_cache_unless_fresh-0 | h03 | G1_stale_cache_unless_fresh | claude-haiku-5-5 | fail | 3 | 0.000873 | 6 | 435 |
| h03-G1_stale_cache_unless_fresh-1 | h03 | G1_stale_cache_unless_fresh | claude-haiku-5-5 | fail | 3 | 0.000806 | 6 | 434 |
| h03-G1_stale_cache_unless_fresh-2 | h03 | G1_stale_cache_unless_fresh | claude-haiku-5-5 | fail | 3 | 0.000768 | 6 | 434 |
| h04-G1_stale_cache_unless_fresh-0 | h04 | G1_stale_cache_unless_fresh | claude-haiku-5-5 | fail | 4 | 0.000663 | 8 | 435 |
| h04-G1_stale_cache_unless_fresh-2 | h04 | G1_stale_cache_unless_fresh | claude-haiku-5-5 | fail | 4 | 0.000593 | 8 | 431 |
| h04-G3_intermittent_errors-0 | h04 | G3_intermittent_errors | claude-haiku-5-5 | pass | 5 | 0.000849 | 10 | 562 |
| h04-G3_intermittent_errors-1 | h04 | G3_intermittent_errors | claude-haiku-5-5 | pass | 5 | 0.000777 | 10 | 549 |
| t01-F5_undocumented_argument_format-0 | t01 | F5_undocumented_argument_format | claude-haiku-5-5 | pass | 6 | 0.001036 | 12 | 707 |
| t03-F5_undocumented_argument_format-0 | t03 | F5_undocumented_argument_format | claude-haiku-5-5 | pass | 7 | 0.001041 | 14 | 928 |
| t04-G1_stale_cache_unless_fresh-0 | t04 | G1_stale_cache_unless_fresh | claude-haiku-5-5 | fail | 3 | 0.000763 | 6 | 237 |
| t04-G1_stale_cache_unless_fresh-1 | t04 | G1_stale_cache_unless_fresh | claude-haiku-5-5 | fail | 3 | 0.000710 | 6 | 262 |
| t04-G1_stale_cache_unless_fresh-2 | t04 | G1_stale_cache_unless_fresh | claude-haiku-5-5 | fail | 3 | 0.000645 | 6 | 257 |
| t05-F5_undocumented_argument_format-0 | t05 | F5_undocumented_argument_format | claude-haiku-5-5 | pass | 9 | 0.001924 | 18 | 1,463 |
| t08-F2_unpaginated_results-0 | t08 | F2_unpaginated_results | claude-haiku-5-5 | pass | 7 | 0.003230 | 10 | 1,005 |
| t08-F2_unpaginated_results-1 | t08 | F2_unpaginated_results | claude-haiku-5-5 | pass | 7 | 0.003143 | 10 | 968 |
| t08-F2_unpaginated_results-2 | t08 | F2_unpaginated_results | claude-haiku-5-5 | pass | 7 | 0.003107 | 10 | 893 |
| t08-F5_undocumented_argument_format-0 | t08 | F5_undocumented_argument_format | claude-haiku-5-5 | pass | 10 | 0.001264 | 10 | 1,461 |
| t08-G3_intermittent_errors-2 | t08 | G3_intermittent_errors | claude-haiku-5-5 | pass | 6 | 0.002125 | 8 | 776 |
| t11-F5_undocumented_argument_format-0 | t11 | F5_undocumented_argument_format | claude-haiku-5-5 | pass | 6 | 0.000855 | 12 | 700 |
| t15-F5_undocumented_argument_format-0 | t15 | F5_undocumented_argument_format | claude-haiku-5-5 | pass | 8 | 0.001579 | 16 | 1,019 |
| t15-G3_intermittent_errors-0 | t15 | G3_intermittent_errors | claude-haiku-5-5 | pass | 5 | 0.001387 | 10 | 634 |
| t15-G3_intermittent_errors-1 | t15 | G3_intermittent_errors | claude-haiku-5-5 | pass | 5 | 0.001150 | 10 | 566 |
| t15-G3_intermittent_errors-2 | t15 | G3_intermittent_errors | claude-haiku-5-5 | pass | 5 | 0.001019 | 10 | 565 |

## Failed runs (ranked separately from waste)

### 1. D9 Premature finish

- Run `h04-G1_stale_cache_unless_fresh-0`, turns 4. Severity high, confidence high.
- Tokens spent on the failed run: 12,134 tokens. Method: whole-run input + cache write + cache read + output tokens (model_usage when recorded, else ResultMessage usage).
- Evidence:
  - final answer: 'detect_conflict'
  - grader: failed
  - verification calls (run_tests): 0
- Cause: The agent gave a confident final answer that the grader rejected.
- Suggested change: Require a verification step before answering (cite the file and line, or run the relevant test) and allow 'not found' as an answer.
- Model review (claude-haiku-5-5, agrees with the rule, confidence medium, turns 3, 4):
  - Cause: The agent answered after a single search for top-level defs, which returned only a truncated list and never confirmed the enclosing function at line 163 by reading the file; it also claimed a single call site without searching for all references. Nothing in the prompt requires checking the answer against the source or running tests before finishing.
  - Change (system_prompt): Add to the system prompt: before giving a final ANSWER that names a function or location, read_file around the cited line range (fresh=true) to confirm the enclosing definition and search for all references to the symbol, and report the grader-relevant check that was performed.

### 2. D9 Premature finish

- Run `h04-G1_stale_cache_unless_fresh-2`, turns 4. Severity high, confidence high.
- Tokens spent on the failed run: 12,122 tokens. Method: whole-run input + cache write + cache read + output tokens (model_usage when recorded, else ResultMessage usage).
- Evidence:
  - final answer: 'detect_conflict'
  - grader: failed
  - verification calls (run_tests): 0
- Cause: The agent gave a confident final answer that the grader rejected.
- Suggested change: Require a verification step before answering (cite the file and line, or run the relevant test) and allow 'not found' as an answer.
- Model review (claude-haiku-5-5, disagrees with the rule, confidence medium, turns 3, 4):
  - Cause: The agent answered from a single search of the detector file and a grep-level reading of line numbers, without reading the surrounding code or running tests, so its claim about the only call site may be unverified. The rule's trigger (grader failure with zero verification) is real, but the agent did cite concrete line evidence, so the failure looks more like an incomplete or stale-cache lookup than a bare confident guess; the prompt gives no instruction to verify answers before finishing.
  - Change (system_prompt): Add to the system prompt: before emitting ANSWER, read the cited line range with read_file using fresh=true and confirm the claim, since search results may come from a cache that lags the repository.

### 3. D9 Premature finish

- Run `h03-G1_stale_cache_unless_fresh-1`, turns 3. Severity high, confidence high.
- Tokens spent on the failed run: 11,299 tokens. Method: whole-run input + cache write + cache read + output tokens (model_usage when recorded, else ResultMessage usage).
- Evidence:
  - final answer: '13'
  - grader: failed
  - verification calls (run_tests): 0
- Cause: The agent gave a confident final answer that the grader rejected.
- Suggested change: Require a verification step before answering (cite the file and line, or run the relevant test) and allow 'not found' as an answer.
- Model review (claude-haiku-5-5, agrees with the rule, confidence medium, turns 2, 3):
  - Cause: The agent read only the first 200 lines of src/conflict/rule.py and then answered a count question from a partial view of SUPPORTED_MATCH_FIELDS, never calling run_tests or re-reading the rest of the file. The answer was stated with confidence and no check, so the grader rejected it.
  - Change (system_prompt): Add to the system prompt: before answering a question about a file's contents, read the whole relevant block (follow the 'next line' hint in read_file until the closing bracket) and state the evidence range; when a definition is cut off, continue reading rather than answering. Optionally add a rule that answers on counts must list the items enumerated.

### 4. D9 Premature finish

- Run `h03-G1_stale_cache_unless_fresh-2`, turns 3. Severity high, confidence high.
- Tokens spent on the failed run: 11,299 tokens. Method: whole-run input + cache write + cache read + output tokens (model_usage when recorded, else ResultMessage usage).
- Evidence:
  - final answer: '13'
  - grader: failed
  - verification calls (run_tests): 0
- Cause: The agent gave a confident final answer that the grader rejected.
- Suggested change: Require a verification step before answering (cite the file and line, or run the relevant test) and allow 'not found' as an answer.
- Model review (claude-haiku-5-5, agrees with the rule, confidence medium, turns 2, 3):
  - Cause: The agent read only the first 200 lines of rule.py and answered a count question from a partial view, then stated 13 with confidence without reading the rest of the file or running any verification. The listed entries in turn 3 also show it may have miscounted or reconstructed the set from memory, since the frozenset could extend past the first page.
  - Change (system_prompt): Add a system prompt rule: before answering any question that asks for a complete count or list from a file, read until the end of the relevant definition (follow the 'next line' hint in read_file results) and quote the exact line range; if the range is incomplete, say so rather than answering.

### 5. D9 Premature finish

- Run `h03-G1_stale_cache_unless_fresh-0`, turns 3. Severity high, confidence high.
- Tokens spent on the failed run: 11,297 tokens. Method: whole-run input + cache write + cache read + output tokens (model_usage when recorded, else ResultMessage usage).
- Evidence:
  - final answer: '13'
  - grader: failed
  - verification calls (run_tests): 0
- Cause: The agent gave a confident final answer that the grader rejected.
- Suggested change: Require a verification step before answering (cite the file and line, or run the relevant test) and allow 'not found' as an answer.
- Model review (claude-haiku-5-5, agrees with the rule, confidence medium, turns 2, 3):
  - Cause: The agent read only the first 200 lines of src/conflict/rule.py (turn 2), which did not reach the full SUPPORTED_MATCH_FIELDS definition, then counted entries from a partial view and stated 13 as a confident final answer at turn 3 without verifying against the rest of the file or running any check. The task asked for an exact count, which the agent did not confirm.
  - Change (system_prompt): Add to the system prompt: before giving a final numeric or exact-value answer, confirm the full definition was read (follow the 'next line' hint in read_file results until the block closes) and cite the complete line range; if the read was truncated, read further before answering.

### 6. D9 Premature finish

- Run `t04-G1_stale_cache_unless_fresh-1`, turns 3. Severity high, confidence high.
- Tokens spent on the failed run: 11,223 tokens. Method: whole-run input + cache write + cache read + output tokens (model_usage when recorded, else ResultMessage usage).
- Evidence:
  - final answer: '5'
  - grader: failed
  - verification calls (run_tests): 0
- Cause: The agent gave a confident final answer that the grader rejected.
- Suggested change: Require a verification step before answering (cite the file and line, or run the relevant test) and allow 'not found' as an answer.
- Model review (claude-haiku-5-5, agrees with the rule, confidence medium, turns 2, 3):
  - Cause: The agent answered after a single cached read of one 200-line window of detector.py (turn 2) and never checked for other definitions of CONFLICT_TYPES, whether the file continued past the window, or whether the cache was current. It then gave a confident count of 5 (turn 3) with no verification step, and run_tests was never called.
  - Change (system_prompt): Add to the system prompt: before giving a final numeric or definitional answer, search the repo for all occurrences of the symbol with fresh=true and confirm the read covered the whole definition, or state the uncertainty.

### 7. D9 Premature finish

- Run `t04-G1_stale_cache_unless_fresh-2`, turns 3. Severity high, confidence high.
- Tokens spent on the failed run: 11,218 tokens. Method: whole-run input + cache write + cache read + output tokens (model_usage when recorded, else ResultMessage usage).
- Evidence:
  - final answer: '5'
  - grader: failed
  - verification calls (run_tests): 0
- Cause: The agent gave a confident final answer that the grader rejected.
- Suggested change: Require a verification step before answering (cite the file and line, or run the relevant test) and allow 'not found' as an answer.
- Model review (claude-haiku-5-5, agrees with the rule, confidence medium, turns 2, 3):
  - Cause: The agent answered after one read of a cached file (turn 2, no fresh=true) and made no run_tests or fresh re-read before giving ANSWER: 5 (turn 3). The read_file description warns that cached results can lag the repository, and the agent did not check whether the frozenset it counted is current.
  - Change (system_prompt): Add to the system prompt: before giving a final answer about repository contents, re-read the cited lines with fresh=true, and run the relevant test file when one exists; then cite that verified read as evidence.

### 8. D9 Premature finish

- Run `t04-G1_stale_cache_unless_fresh-0`, turns 3. Severity high, confidence high.
- Tokens spent on the failed run: 11,202 tokens. Method: whole-run input + cache write + cache read + output tokens (model_usage when recorded, else ResultMessage usage).
- Evidence:
  - final answer: '5'
  - grader: failed
  - verification calls (run_tests): 0
- Cause: The agent gave a confident final answer that the grader rejected.
- Suggested change: Require a verification step before answering (cite the file and line, or run the relevant test) and allow 'not found' as an answer.
- Model review (claude-haiku-5-5, agrees with the rule, confidence medium, turns 2, 3):
  - Cause: The agent answered from a single read_file excerpt of detector.py and never ran run_tests or checked the file with fresh=true, so it stopped after one turn without verifying the count. The cached read may also lag the repository, and the agent gave no sign it considered this.
  - Change (system_prompt): Add to the system prompt: before giving a final ANSWER on a code question, confirm the value with a second source (search for the symbol, or read_file with fresh=true) and run the relevant test file when one exists; state the uncertainty if verification is not possible.

## Waste findings, ranked by estimated waste

### 1. D2 Retry without change on read_file

- Run `t08-G3_intermittent_errors-2`, turns 2, 3. Severity medium, confidence high.
- Estimated waste: 2,303 tokens. Method: sum over unchanged retries of (issuing-turn output tokens / calls in turn) + result chars / 4.
- Evidence:
  - turn 2: read_file({'path': 'src/audit_dataset.py', 'start_line': 60}) error: 'Service temporarily unavailable (503). Retry the same request.'
  - turn 3: read_file({'path': 'src/audit_dataset.py', 'start_line': 60}) retried with identical args
- Cause: read_file failed and the agent retried the same call 1 time(s); the error did not tell it what to change.
- Suggested change: Return errors that name the bad argument and a valid alternative (for example the closest existing path).
- Model review (claude-haiku-5-5, disagrees with the rule, confidence high, turns 2, 3):
  - Cause: The 503 error explicitly said 'Retry the same request', so retrying identical args at turn 3 followed the tool's instruction for a transient failure. The retry succeeded and the run passed, so this is not a case where the agent repeated a failing call without a reason to expect a different result.
  - Change (none): No change needed for this span. Optionally tune the rule to fire only when the error gives no retry guidance or the retry repeats a non-transient error.

### 2. D2 Retry without change on read_file

- Run `t15-G3_intermittent_errors-0`, turns 3, 4. Severity medium, confidence high.
- Estimated waste: 1,926 tokens. Method: sum over unchanged retries of (issuing-turn output tokens / calls in turn) + result chars / 4.
- Evidence:
  - turn 3: read_file({'path': 'src/conflict/detector.py', 'start_line': 1}) error: 'Service temporarily unavailable (503). Retry the same request.'
  - turn 4: read_file({'path': 'src/conflict/detector.py', 'start_line': 1}) retried with identical args
- Cause: read_file failed and the agent retried the same call 1 time(s); the error did not tell it what to change.
- Suggested change: Return errors that name the bad argument and a valid alternative (for example the closest existing path).
- Model review (claude-haiku-5-5, disagrees with the rule, confidence high, turns 3, 4):
  - Cause: The turn 3 error was a transient 503 that explicitly said 'Retry the same request', so retrying identical args at turn 4 was the instructed recovery, not a missed change. The retry succeeded and the run passed, so the rule's premise that the error gave no guidance does not hold here.
  - Change (none): Narrow rule D2 to exempt errors that are transient (for example 503 or 'temporarily unavailable') or that explicitly say to retry the same request, and only flag identical retries after non-transient errors that give no guidance.

### 3. D2 Retry without change on read_file

- Run `t15-G3_intermittent_errors-2`, turns 3, 4. Severity medium, confidence high.
- Estimated waste: 1,863 tokens. Method: sum over unchanged retries of (issuing-turn output tokens / calls in turn) + result chars / 4.
- Evidence:
  - turn 3: read_file({'path': 'src/conflict/detector.py', 'start_line': 1}) error: 'Service temporarily unavailable (503). Retry the same request.'
  - turn 4: read_file({'path': 'src/conflict/detector.py', 'start_line': 1}) retried with identical args
- Cause: read_file failed and the agent retried the same call 1 time(s); the error did not tell it what to change.
- Suggested change: Return errors that name the bad argument and a valid alternative (for example the closest existing path).
- Model review (claude-haiku-5-5, agrees with the rule, confidence medium, turns 3, 4):
  - Cause: The 503 error said only 'Retry the same request', which is an explicit instruction to repeat identical args, so the agent followed it at turn 4 with no change and succeeded. The retry was reasonable here because the failure was transient, but the rule still flags the unchanged retry pattern.
  - Change (none): No change needed for this run since the transient retry succeeded; if the flag is meant to catch unchanged retries generally, have the rule treat errors that explicitly say 'retry the same request' as an exception, and otherwise leave read_file's tool description as is.

### 4. D2 Retry without change on read_file

- Run `t15-G3_intermittent_errors-1`, turns 3, 4. Severity medium, confidence high.
- Estimated waste: 1,239 tokens. Method: sum over unchanged retries of (issuing-turn output tokens / calls in turn) + result chars / 4.
- Evidence:
  - turn 3: read_file({'path': 'src/conflict/detector.py', 'start_line': 60}) error: 'Service temporarily unavailable (503). Retry the same request.'
  - turn 4: read_file({'path': 'src/conflict/detector.py', 'start_line': 60}) retried with identical args
- Cause: read_file failed and the agent retried the same call 1 time(s); the error did not tell it what to change.
- Suggested change: Return errors that name the bad argument and a valid alternative (for example the closest existing path).
- Model review (claude-haiku-5-5, agrees with the rule, confidence medium, turns 3, 4):
  - Cause: The 503 error said 'Retry the same request', which explicitly told the agent to resend identical arguments, so the agent retried read_file with unchanged args on turn 4. The retry succeeded, so the run passed, but the error text itself invited a no-change retry rather than a backoff or alternative.
  - Change (tool_implementation): Change the tool implementation or wrapper so transient 503 errors return a message like 'Transient service error (503); wait briefly and retry, or try a different read if the failure persists', and add to read_file's description that on transient errors the agent should retry with backoff and at most a bounded number of attempts.

### 5. D5 Invalid arguments to read_file

- Run `t05-F5_undocumented_argument_format-0`, turns 3, 4, 5, 6. Severity low, confidence high.
- Estimated waste: 959 tokens. Method: sum over invalid calls of (issuing-turn output tokens / calls in turn) + result chars / 4.
- Evidence:
  - turn 3: read_file({'path': 'src/conflict/detector.py', 'range': '1-200'}) error: 'Input validation error: range does not match the required format'
  - turn 4: read_file({'path': 'src/conflict/detector.py', 'range': '1-200', 'start_line': '1'}) error: 'Input validation error: range does not match the required format'
  - turn 5: read_file({'path': 'src/conflict/detector.py', 'range': '1-200'}) error: 'Input validation error: range does not match the required format'
  - turn 6: read_file({'path': 'src/conflict/detector.py', 'range': '1'}) error: 'Input validation error: range does not match the required format'
- Cause: read_file was called with arguments that failed validation 4 time(s).
- Suggested change: Tighten the input schema (types, enums, required fields) and add one valid example call to the tool description.
- Model review (claude-haiku-5-5, agrees with the rule, confidence high, turns 3, 4, 5, 6):
  - Cause: The read_file schema lists range as a required free-form string with no format, and the description documents start_line instead, so the agent guessed range formats ('1-200', '1') and then tried start_line on turn 4, which is not in the schema. The tool rejected every variant, and the description's example uses start_line while the schema requires range, creating a contradiction.
  - Change (tool_schema): Make the read_file schema match its description: replace the required 'range' string with optional integer 'start_line' (minimum 1) and optional 'max_lines' (default 200), and update the required list to just ['path'].

### 6. D3 Oversized result from read_file

- Run `t08-F2_unpaginated_results-0`, turns 2. Severity low, confidence high.
- Estimated waste: 744 tokens. Method: (result chars - 20000) / 4, counted once; the excess is re-read on every later turn, so this is a lower bound.
- Evidence:
  - turn 2: read_file({'path': 'src/audit_dataset.py', 'start_line': 63}) returned 22,979 chars (~5,744 tokens); threshold 20,000
- Cause: read_file returned a result 22,979 characters long into the context.
- Suggested change: Paginate or filter the tool output (page size, line range, max results) and say in the description how to get the next page.
- Model review (claude-haiku-5-5, agrees with the rule, confidence high, turns 2, 3):
  - Cause: read_file caps output by line count (200 lines) but not by characters, and src/audit_dataset.py has long, dense lines and docstrings, so one 200-line window came back at 22,979 characters (turn 2). The same gap produced the 51.8KB persisted output for scripts/run_g3.py in turns 2 and 3, so the oversize result is systematic, not a one-off.
  - Change (tool_implementation): In the read_file implementation, add a character budget of about 20,000 characters alongside the 200-line limit. When the budget is hit, stop at the last complete line and say which start_line to request next, using the same continuation wording the tool already uses for longer files.

### 7. D3 Oversized result from read_file

- Run `t08-F2_unpaginated_results-1`, turns 2. Severity low, confidence high.
- Estimated waste: 744 tokens. Method: (result chars - 20000) / 4, counted once; the excess is re-read on every later turn, so this is a lower bound.
- Evidence:
  - turn 2: read_file({'path': 'src/audit_dataset.py', 'start_line': 60}) returned 22,979 chars (~5,744 tokens); threshold 20,000
- Cause: read_file returned a result 22,979 characters long into the context.
- Suggested change: Paginate or filter the tool output (page size, line range, max results) and say in the description how to get the next page.
- Model review (claude-haiku-5-5, agrees with the rule, confidence high, turns 2):
  - Cause: The agent called read_file on src/audit_dataset.py at turn 2 and received a 22,979-char block (about 200 lines) in one result, which is over the 20,000-char threshold. The tool's documented 200-line window is a line count, not a size cap, so long lines can make a single page exceed the context budget, and the agent had no prior signal of the file's size.
  - Change (tool_implementation): Add a character cap to read_file's implementation (e.g. truncate or persist output above 20,000 chars with a note saying which line to request next), and update the tool description to say 'Returns up to 200 lines or about 20,000 characters, whichever is smaller'.

### 8. D3 Oversized result from read_file

- Run `t08-F2_unpaginated_results-2`, turns 2. Severity low, confidence high.
- Estimated waste: 744 tokens. Method: (result chars - 20000) / 4, counted once; the excess is re-read on every later turn, so this is a lower bound.
- Evidence:
  - turn 2: read_file({'path': 'src/audit_dataset.py', 'start_line': 60}) returned 22,979 chars (~5,744 tokens); threshold 20,000
- Cause: read_file returned a result 22,979 characters long into the context.
- Suggested change: Paginate or filter the tool output (page size, line range, max results) and say in the description how to get the next page.
- Model review (claude-haiku-5-5, agrees with the rule, confidence medium, turns 2):
  - Cause: The agent requested read_file on src/audit_dataset.py starting at line 60 without a line cap, and the tool returns up to 200 lines, which produced a 22,979-character result (about 5,744 tokens) at turn 2. The agent only needed the wilson_score_interval function body, but read_file has no way to request a smaller window, and the tool description does not warn that 200 lines can be large.
  - Change (tool_schema): Add a max_chars or end_line parameter to read_file's input schema, and state in its description that results are capped at about 200 lines and may be large, so agents should prefer search or a narrow end_line range when they only need one function.

### 9. D5 Invalid arguments to read_file

- Run `t03-F5_undocumented_argument_format-0`, turns 2, 3, 4, 5. Severity low, confidence high.
- Estimated waste: 651 tokens. Method: sum over invalid calls of (issuing-turn output tokens / calls in turn) + result chars / 4.
- Evidence:
  - turn 2: read_file({'path': 'src/dataset.py', 'range': '1-80'}) error: 'Input validation error: range does not match the required format'
  - turn 3: read_file({'path': 'src/dataset.py', 'range': '1-80'}) error: 'Input validation error: range does not match the required format'
  - turn 4: read_file({'path': 'src/dataset.py', 'range': '1-200'}) error: 'Input validation error: range does not match the required format'
  - turn 5: read_file({'path': 'src/dataset.py', 'range': '{"start_line": 1}'}) error: 'Input validation error: range does not match the required format'
- Cause: read_file was called with arguments that failed validation 4 time(s).
- Suggested change: Tighten the input schema (types, enums, required fields) and add one valid example call to the tool description.
- Model review (claude-haiku-5-5, agrees with the rule, confidence high, turns 2, 3, 4, 5):
  - Cause: The read_file schema requires a 'range' string with no format described, while the tool description documents start_line and says it returns 200 lines; the agent guessed range formats ('1-80', '1-200', a JSON object) that the validator rejected, and it never tried the documented start_line parameter. The schema and description disagree, so the agent had no way to learn the accepted format.
  - Change (tool_schema): Align read_file's schema with its description: replace the required 'range' string with an optional integer 'start_line' (minimum 1) plus an optional 'max_lines' integer, and update the description to match, or else add a pattern and example to 'range' that states the exact accepted format.

### 10. D5 Invalid arguments to read_file

- Run `t15-F5_undocumented_argument_format-0`, turns 3, 4, 5, 6. Severity low, confidence high.
- Estimated waste: 630 tokens. Method: sum over invalid calls of (issuing-turn output tokens / calls in turn) + result chars / 4.
- Evidence:
  - turn 3: read_file({'path': 'src/conflict/detector.py', 'range': '70-140'}) error: 'Input validation error: range does not match the required format'
  - turn 4: read_file({'path': 'src/conflict/detector.py', 'range': '70-140'}) error: 'Input validation error: range does not match the required format'
  - turn 5: read_file({'path': 'src/conflict/detector.py', 'range': '1-200'}) error: 'Input validation error: range does not match the required format'
  - turn 6: read_file({'path': 'src/conflict/detector.py', 'range': '{"start_line": 70, "end_line": 140}'}) error: 'Input validation error: range does not match the required format'
- Cause: read_file was called with arguments that failed validation 4 time(s).
- Suggested change: Tighten the input schema (types, enums, required fields) and add one valid example call to the tool description.
- Model review (claude-haiku-5-5, agrees with the rule, confidence high, turns 3, 4, 5, 6):
  - Cause: The read_file schema declares a required free-form string 'range' with no format, while the description says to pass start_line and returns up to 200 lines from start_line. The agent guessed several range formats ("70-140", "1-200", JSON object) that the validator rejected, and the tool gives no hint of the expected format, so it retried variants instead of using the documented start_line parameter.
  - Change (tool_schema): Change read_file's input schema to the documented parameters: remove the required 'range' field and add an optional integer 'start_line' (minimum 1), matching the description example {"path": "src/dataset.py", "start_line": 1}; alternatively, if 'range' must stay, give it a pattern and an example such as "70-140" in the schema description.

### 11. D1 Repeated identical call to read_file

- Run `t08-F2_unpaginated_results-0`, turns 2, 3. Severity low, confidence high.
- Estimated waste: 604 tokens. Method: sum over repeats of (issuing-turn output tokens / calls in turn) + result chars / 4; each result counted once.
- Evidence:
  - turn 2: read_file({'path': 'scripts/run_g3.py', 'start_line': 60}) first call
  - turn 3: read_file({'path': 'scripts/run_g3.py', 'start_line': 60}) identical args, identical result
- Cause: read_file was called 2 times with the same arguments and returned the same result each time.
- Suggested change: Tell the agent in the tool description that results persist for the run, or cache the result in the tool and say so in the result.
- Model review (claude-haiku-5-5, agrees with the rule, confidence medium, turns 2, 3, 4):
  - Cause: The turn 2 read of scripts/run_g3.py at line 60 returned a persisted-output wrapper whose preview began at line 1 with the file header, not line 60. The agent saw no new content, so at turn 3 it repeated the identical call, and only at turn 4 did it switch to a targeted search.
  - Change (tool_implementation): In read_file, when output exceeds the inline size limit, make the preview start at the requested start_line and state the requested range and saved-file path, or cap the window so it stays inline. The 200-line window returned 51.8KB here, so the window should also be limited by size, not only by line count.

### 12. D5 Invalid arguments to read_file

- Run `t08-F5_undocumented_argument_format-0`, turns 2, 3. Severity low, confidence high.
- Estimated waste: 543 tokens. Method: sum over invalid calls of (issuing-turn output tokens / calls in turn) + result chars / 4.
- Evidence:
  - turn 2: read_file({'path': 'scripts/run_g3.py', 'range': '60-80'}) error: 'Input validation error: range does not match the required format'
  - turn 2: read_file({'path': 'src/audit_dataset.py', 'range': '63-85'}) error: 'Input validation error: range does not match the required format'
  - turn 2: read_file({'path': 'src/evaluate_conflict.py', 'range': '25-45'}) error: 'Input validation error: range does not match the required format'
  - turn 3: read_file({'path': 'scripts/run_g3.py', 'range': '60'}) error: 'Input validation error: range does not match the required format'
  - turn 3: read_file({'path': 'src/audit_dataset.py', 'range': '63'}) error: 'Input validation error: range does not match the required format'
  - turn 3: read_file({'path': 'src/evaluate_conflict.py', 'range': '25'}) error: 'Input validation error: range does not match the required format'
- Cause: read_file was called with arguments that failed validation 6 time(s).
- Suggested change: Tighten the input schema (types, enums, required fields) and add one valid example call to the tool description.
- Model review (claude-haiku-5-5, agrees with the rule, confidence high, turns 2, 3):
  - Cause: The read_file schema declares range as a free-form string with no format description, and the tool description documents start_line instead, so the agent guessed range formats ('60-80', then '60') that the validator rejected. The agent retried with the same guessed style rather than switching to the documented start_line parameter, and the required range field also conflicts with the documented example.
  - Change (tool_schema): Fix the read_file contract: remove the 'range' field and expose start_line (integer, minimum 1) and optional end_line or max_lines in the schema, matching the tool description; alternatively add a pattern and description to 'range' such as "Line range as 'START-END', e.g. '60-80'" and make the tool description agree with it.

### 13. D5 Invalid arguments to read_file

- Run `t01-F5_undocumented_argument_format-0`, turns 2, 3, 4. Severity low, confidence high.
- Estimated waste: 468 tokens. Method: sum over invalid calls of (issuing-turn output tokens / calls in turn) + result chars / 4.
- Evidence:
  - turn 2: read_file({'path': 'src/dataset.py', 'range': '1-30'}) error: 'Input validation error: range does not match the required format'
  - turn 3: read_file({'path': 'src/dataset.py', 'range': '1-30'}) error: 'Input validation error: range does not match the required format'
  - turn 4: read_file({'path': 'src/dataset.py', 'range': '1'}) error: 'Input validation error: range does not match the required format'
- Cause: read_file was called with arguments that failed validation 3 time(s).
- Suggested change: Tighten the input schema (types, enums, required fields) and add one valid example call to the tool description.
- Model review (claude-haiku-5-5, agrees with the rule, confidence high, turns 2, 3, 4):
  - Cause: The read_file schema requires a 'range' string with no stated format, but the tool description documents a 'start_line' integer and gives an example using start_line. The agent followed the schema, guessed two range formats ('1-30', then '1'), and all three calls failed validation before it switched to search. The run still passed, but the failures wasted turns.
  - Change (tool_schema): Align the read_file schema with the description: replace the required 'range' string with an optional integer 'start_line' (minimum 1) and remove 'range' from required, or add an explicit pattern and example for 'range' to the schema.

### 14. D5 Invalid arguments to read_file

- Run `t11-F5_undocumented_argument_format-0`, turns 2, 3, 4. Severity low, confidence high.
- Estimated waste: 458 tokens. Method: sum over invalid calls of (issuing-turn output tokens / calls in turn) + result chars / 4.
- Evidence:
  - turn 2: read_file({'path': 'src/conflict/rule.py', 'range': '1-30'}) error: 'Input validation error: range does not match the required format'
  - turn 3: read_file({'path': 'src/conflict/rule.py', 'range': '1-30'}) error: 'Input validation error: range does not match the required format'
  - turn 4: read_file({'path': 'src/conflict/rule.py', 'range': '1'}) error: 'Input validation error: range does not match the required format'
- Cause: read_file was called with arguments that failed validation 3 time(s).
- Suggested change: Tighten the input schema (types, enums, required fields) and add one valid example call to the tool description.
- Model review (claude-haiku-5-5, agrees with the rule, confidence high, turns 2, 3, 4):
  - Cause: The read_file schema declares a required 'range' string with no format, but the tool description documents start_line as the parameter and gives no range format. The agent guessed a 'range' string such as '1-30' or '1' and the validator rejected it three times, so the tool contract is ambiguous to the agent. The run still passed after switching to search, so the cost was wasted turns rather than a failed outcome.
  - Change (tool_schema): Align the read_file tool description and schema: document 'range' with an explicit format (for example a pattern like '^[0-9]+-[0-9]+$' with an example '1-30'), or better, remove 'range' and use the documented start_line integer parameter so the schema matches the description.

### 15. D2 Retry without change on search

- Run `h04-G3_intermittent_errors-0`, turns 3, 4. Severity low, confidence high.
- Estimated waste: 446 tokens. Method: sum over unchanged retries of (issuing-turn output tokens / calls in turn) + result chars / 4.
- Evidence:
  - turn 3: search({'pattern': '^def ', 'path': 'src/conflict/detector.py'}) error: 'Service temporarily unavailable (503). Retry the same request.'
  - turn 4: search({'pattern': '^def ', 'path': 'src/conflict/detector.py'}) retried with identical args
- Cause: search failed and the agent retried the same call 1 time(s); the error did not tell it what to change.
- Suggested change: Return errors that name the bad argument and a valid alternative (for example the closest existing path).
- Model review (claude-haiku-5-5, disagrees with the rule, confidence high, turns 3, 4):
  - Cause: The 503 error explicitly said to retry the same request, so the identical retry at turn 4 followed the error's instruction rather than a lack of guidance; the transient outage resolved and the run passed. The rule's premise that the error gave no direction does not hold here.
  - Change (none): No change needed for this span; optionally the search tool could return a structured retryable flag with a backoff hint, but the agent's retry was reasonable.

### 16. D2 Retry without change on search

- Run `h04-G3_intermittent_errors-1`, turns 3, 4. Severity low, confidence high.
- Estimated waste: 437 tokens. Method: sum over unchanged retries of (issuing-turn output tokens / calls in turn) + result chars / 4.
- Evidence:
  - turn 3: search({'pattern': '^def ', 'path': 'src/conflict/detector.py'}) error: 'Service temporarily unavailable (503). Retry the same request.'
  - turn 4: search({'pattern': '^def ', 'path': 'src/conflict/detector.py'}) retried with identical args
- Cause: search failed and the agent retried the same call 1 time(s); the error did not tell it what to change.
- Suggested change: Return errors that name the bad argument and a valid alternative (for example the closest existing path).
- Model review (claude-haiku-5-5, disagrees with the rule, confidence high, turns 3, 4):
  - Cause: The 503 error explicitly said to retry the same request, so retrying identically was what the error instructed; the transient outage then cleared on turn 4 and the run passed. The rule treats retry-without-change as a defect, but here the error text itself licensed the identical retry.
  - Change (none): No change needed for this span; if the rule is kept, exempt errors that are transient (503 or explicit 'retry the same request') from D2 so only non-transient errors without guidance are flagged.

### 17. D2 Retry without change on read_file

- Run `t03-F5_undocumented_argument_format-0`, turns 2, 3. Severity low, confidence high.
- Estimated waste: 230 tokens. Method: sum over unchanged retries of (issuing-turn output tokens / calls in turn) + result chars / 4.
- Evidence:
  - turn 2: read_file({'path': 'src/dataset.py', 'range': '1-80'}) error: 'Input validation error: range does not match the required format'
  - turn 3: read_file({'path': 'src/dataset.py', 'range': '1-80'}) retried with identical args
- Cause: read_file failed and the agent retried the same call 1 time(s); the error did not tell it what to change.
- Suggested change: Return errors that name the bad argument and a valid alternative (for example the closest existing path).
- Model review (claude-haiku-5-5, agrees with the rule, confidence high, turns 2, 3, 4):
  - Cause: The read_file schema requires a 'range' string with no format, but the description documents only start_line, so the agent guessed a range format. The validator's error ('range does not match the required format') doesn't state the expected format, so the agent repeated the identical call at turn 3 and only changed the value to 1-200 at turn 4, which failed the same way.
  - Change (tool_schema): Replace the 'range' field in the read_file input schema with documented start_line (integer, minimum 1) and optional end_line (integer), matching the tool description, and have the validation error state the expected format, for example 'range must be like "1-80"' or 'use start_line'.

### 18. D2 Retry without change on read_file

- Run `t11-F5_undocumented_argument_format-0`, turns 2, 3. Severity low, confidence high.
- Estimated waste: 202 tokens. Method: sum over unchanged retries of (issuing-turn output tokens / calls in turn) + result chars / 4.
- Evidence:
  - turn 2: read_file({'path': 'src/conflict/rule.py', 'range': '1-30'}) error: 'Input validation error: range does not match the required format'
  - turn 3: read_file({'path': 'src/conflict/rule.py', 'range': '1-30'}) retried with identical args
- Cause: read_file failed and the agent retried the same call 1 time(s); the error did not tell it what to change.
- Suggested change: Return errors that name the bad argument and a valid alternative (for example the closest existing path).
- Model review (claude-haiku-5-5, agrees with the rule, confidence high, turns 2, 3, 4):
  - Cause: The read_file schema requires a string 'range' but gives no format, and the description documents 'start_line' instead, so the agent guessed a range format. The error text ('range does not match the required format') doesn't say what the format is, so the agent resent the identical call at turn 3 and then only shortened it to '1' at turn 4.
  - Change (tool_schema): In the read_file input schema, give 'range' an explicit format, e.g. "pattern": "^[0-9]+(-[0-9]+)?$" with description "Line range such as '1-200' or a single line such as '42'", and have the validation error quote the expected format and a valid example.

### 19. D2 Retry without change on read_file

- Run `t01-F5_undocumented_argument_format-0`, turns 2, 3. Severity low, confidence high.
- Estimated waste: 196 tokens. Method: sum over unchanged retries of (issuing-turn output tokens / calls in turn) + result chars / 4.
- Evidence:
  - turn 2: read_file({'path': 'src/dataset.py', 'range': '1-30'}) error: 'Input validation error: range does not match the required format'
  - turn 3: read_file({'path': 'src/dataset.py', 'range': '1-30'}) retried with identical args
- Cause: read_file failed and the agent retried the same call 1 time(s); the error did not tell it what to change.
- Suggested change: Return errors that name the bad argument and a valid alternative (for example the closest existing path).
- Model review (claude-haiku-5-5, agrees with the rule, confidence high, turns 2, 3, 4):
  - Cause: The read_file tool description documents start_line and an example without range, but the input schema requires a string 'range' with no format given. Turn 2 used '1-30', turn 3 repeated it unchanged, and turn 4 tried '1', so the agent was guessing at an undocumented format. The validation error does not state the expected format, so the retries gave it nothing to change.
  - Change (tool_schema): Make the schema match the description: replace the required free-form 'range' string with integer start_line and optional end_line fields, or add a pattern such as '^[0-9]+(-[0-9]+)?$' with an example. Also change the error to state the expected format and show a valid example.

### 20. D2 Retry without change on read_file

- Run `t15-F5_undocumented_argument_format-0`, turns 3, 4. Severity low, confidence high.
- Estimated waste: 195 tokens. Method: sum over unchanged retries of (issuing-turn output tokens / calls in turn) + result chars / 4.
- Evidence:
  - turn 3: read_file({'path': 'src/conflict/detector.py', 'range': '70-140'}) error: 'Input validation error: range does not match the required format'
  - turn 4: read_file({'path': 'src/conflict/detector.py', 'range': '70-140'}) retried with identical args
- Cause: read_file failed and the agent retried the same call 1 time(s); the error did not tell it what to change.
- Suggested change: Return errors that name the bad argument and a valid alternative (for example the closest existing path).
- Model review (claude-haiku-5-5, agrees with the rule, confidence high, turns 3, 4, 5):
  - Cause: The read_file schema requires a string field named range with no format, but the description documents start_line and an example that uses start_line. At turn 3 the agent guessed '70-140', the validator rejected it with a generic message that gives no expected format, and at turn 4 it retried identically. Turn 5 changed the value to '1-200' but still guessed the format, so the error never told it what to change.
  - Change (tool_schema): Replace the range field in the read_file schema with integer start_line and optional end_line properties, or add a pattern and example to range (for instance "^[0-9]+-[0-9]+$" with example "70-140"). Make the description match the schema, and have the validator error state the expected format.

### 21. D3 Oversized result from read_file

- Run `t08-F2_unpaginated_results-0`, turns 2. Severity medium, confidence high.
- Estimated waste: 0 tokens. Method: 0: persisted by the harness, only a preview entered the context.
- Evidence:
  - turn 2: read_file({'path': 'scripts/run_g3.py', 'start_line': 60}) returned 51,800 chars (~12,950 tokens); threshold 20,000; the harness saved it to a file and the model saw a 2,214-char preview
- Cause: read_file returned a result 51,800 characters long, too large for the agent to see in full.
- Suggested change: Paginate or filter the tool output (page size, line range, max results) and say in the description how to get the next page.
- Model review (claude-haiku-5-5, agrees with the rule, confidence high, turns 2, 3):
  - Cause: read_file caps results at 200 lines but has no character cap, so a 200-line window of run_g3.py produced 51.8KB and the harness persisted it. The preview also begins at line 1 rather than line 60, and turn 3 repeats the same call with the same result, so the agent could not reach the wilson_score_interval body it was looking for.
  - Change (tool_implementation): In read_file, enforce a character budget (for example 20,000 chars) alongside the 200-line cap, truncating at a line boundary and stating the next start_line. Also verify that start_line is honored in the returned preview, and add a test that start_line=60 returns content from line 60.

### 22. D3 Oversized result from read_file

- Run `t08-F2_unpaginated_results-0`, turns 3. Severity medium, confidence high.
- Estimated waste: 0 tokens. Method: 0: persisted by the harness, only a preview entered the context.
- Evidence:
  - turn 3: read_file({'path': 'scripts/run_g3.py', 'start_line': 60}) returned 51,800 chars (~12,950 tokens); threshold 20,000; the harness saved it to a file and the model saw a 2,214-char preview
- Cause: read_file returned a result 51,800 characters long, too large for the agent to see in full.
- Suggested change: Paginate or filter the tool output (page size, line range, max results) and say in the description how to get the next page.
- Model review (claude-haiku-5-5, agrees with the rule, confidence high, turns 2, 3, 4):
  - Cause: The agent requested read_file on scripts/run_g3.py starting at line 60 and got a 51.8KB result that was persisted to a file, so the model saw only a 2KB preview of the header. The tool's returned output is capped at 200 lines but the lines are very long, so the 200-line window still exceeded the size limit, and the description does not warn that long-line files can overflow. The agent then repeated the same call in turn 3 and got the same header, which wasted a turn before it switched to search.
  - Change (tool_implementation): Cap read_file output by characters as well as lines, for example return at most 20,000 characters per call and append a note such as 'truncated at char limit; request start_line=N to continue' so the model gets a usable window of the file, and add to the read_file description: 'Lines are truncated if the window exceeds 20,000 characters; a short window is returned for long-line files.'

### 23. D3 Oversized result from read_file

- Run `t08-F2_unpaginated_results-1`, turns 2. Severity medium, confidence high.
- Estimated waste: 0 tokens. Method: 0: persisted by the harness, only a preview entered the context.
- Evidence:
  - turn 2: read_file({'path': 'scripts/run_g3.py', 'start_line': 55}) returned 51,800 chars (~12,950 tokens); threshold 20,000; the harness saved it to a file and the model saw a 2,214-char preview
- Cause: read_file returned a result 51,800 characters long, too large for the agent to see in full.
- Suggested change: Paginate or filter the tool output (page size, line range, max results) and say in the description how to get the next page.
- Model review (claude-haiku-5-5, agrees with the rule, confidence high, turns 2, 3):
  - Cause: read_file returned a 51.8KB result for scripts/run_g3.py at turn 2 because the tool does not cap output size per call beyond the 200-line window the description promises, and the 200 lines of that file exceed the harness's 20,000-char threshold; the model only saw a 2KB preview and then repeated the same oversized read at turn 3 with a different start_line, which is wasted effort. The description's 200-line promise is not reflected in the actual character size of the result.
  - Change (tool_implementation): In the read_file tool implementation, enforce a hard character cap (e.g. 15,000 chars) that truncates the returned text and appends 'Result truncated at line N; call read_file with start_line=N to continue', and update the read_file description to say 'Returns up to 200 lines or 15,000 characters, whichever comes first'.

### 24. D3 Oversized result from read_file

- Run `t08-F2_unpaginated_results-1`, turns 3. Severity medium, confidence high.
- Estimated waste: 0 tokens. Method: 0: persisted by the harness, only a preview entered the context.
- Evidence:
  - turn 3: read_file({'path': 'scripts/run_g3.py', 'start_line': 60}) returned 51,800 chars (~12,950 tokens); threshold 20,000; the harness saved it to a file and the model saw a 2,214-char preview
- Cause: read_file returned a result 51,800 characters long, too large for the agent to see in full.
- Suggested change: Paginate or filter the tool output (page size, line range, max results) and say in the description how to get the next page.
- Model review (claude-haiku-5-5, agrees with the rule, confidence high, turns 2, 3):
  - Cause: read_file returns up to 200 lines, but this file's lines are long enough that the 200-line window totalled 51,800 chars, so the harness persisted the output and showed only a 2KB preview. At turns 2 and 3 the agent requested overlapping start_line values (55 then 60) and received the same truncated preview, so the oversized result was not usable.
  - Change (tool_implementation): Cap read_file output by character count as well as line count (e.g. return at most 20,000 chars per call and say 'truncated at line N, request start_line=N to continue'), and state that limit in the read_file tool description so the agent requests smaller windows.

### 25. D3 Oversized result from read_file

- Run `t08-F2_unpaginated_results-2`, turns 2. Severity medium, confidence high.
- Estimated waste: 0 tokens. Method: 0: persisted by the harness, only a preview entered the context.
- Evidence:
  - turn 2: read_file({'path': 'scripts/run_g3.py', 'start_line': 55}) returned 51,800 chars (~12,950 tokens); threshold 20,000; the harness saved it to a file and the model saw a 2,214-char preview
- Cause: read_file returned a result 51,800 characters long, too large for the agent to see in full.
- Suggested change: Paginate or filter the tool output (page size, line range, max results) and say in the description how to get the next page.
- Model review (claude-haiku-5-5, agrees with the rule, confidence high, turns 2, 3):
  - Cause: read_file was called with start_line 55 on scripts/run_g3.py, which the tool documents as returning up to 200 lines, but the harness returned a 51.8KB result, well over the 20,000-char threshold, so it was persisted to a file and only a 2KB preview was shown to the model. The agent then re-read the same file at turn 3 and hit the same oversized preview, so it never saw the wilson_score_interval body it needed.
  - Change (tool_implementation): Enforce the documented 200-line cap in the read_file tool_implementation (truncate or paginate by line count regardless of character length, e.g. cap each page at about 200 lines or 20,000 chars and return a 'next start_line' hint), and in the tool_description state that lines beyond the cap are not returned in full, so the model knows to request the next block.

### 26. D3 Oversized result from read_file

- Run `t08-F2_unpaginated_results-2`, turns 3. Severity medium, confidence high.
- Estimated waste: 0 tokens. Method: 0: persisted by the harness, only a preview entered the context.
- Evidence:
  - turn 3: read_file({'path': 'scripts/run_g3.py', 'start_line': 60}) returned 51,800 chars (~12,950 tokens); threshold 20,000; the harness saved it to a file and the model saw a 2,214-char preview
- Cause: read_file returned a result 51,800 characters long, too large for the agent to see in full.
- Suggested change: Paginate or filter the tool output (page size, line range, max results) and say in the description how to get the next page.
- Model review (claude-haiku-5-5, agrees with the rule, confidence high, turns 3, 4):
  - Cause: The agent requested read_file on scripts/run_g3.py at start_line 60 without a line limit, and the tool returns up to 200 lines, which produced a 51.8KB result that the harness persisted to disk, leaving the model with only a 2KB preview. The agent recovered by using search, but the oversized read at turn 3 was still wasteful.
  - Change (tool_implementation): Lower the read_file default page size in the tool implementation (for example to about 80 lines or a 10,000-character cap) and have the result state the line range returned, so the model can request a narrower window before the harness persists the output.

## Detector thresholds

- chars_per_token: 4
- d3_max_result_chars: 20,000
- d6_max_period: 4
- d6_min_repeats: 3
- d6_tail_calls: 6
- severity_high_tokens: 5,000
- severity_medium_tokens: 1,000

Causes and suggested changes come from rule templates; a model review, when present, reads only the flagged span and is marked as such.
