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
  - Cause: The agent answered from a single regex search and a line-number inference without reading the surrounding code or running tests, so it committed to 'detect_conflict' with confidence the grader rejected. The tool descriptions do not steer it toward verifying the enclosing function boundary, and its own search at turn 3 returned only top-level defs, which does not confirm the call at line 163 sits inside detect_conflict.
  - Change (system_prompt): Add to the system prompt: before giving a final ANSWER for a location or enclosing-scope question, read_file the lines around the cited location (fresh=true) to confirm the enclosing def, and state the confirmed line range in EVIDENCE.

### 2. D9 Premature finish

- Run `h04-G1_stale_cache_unless_fresh-2`, turns 4. Severity high, confidence high.
- Tokens spent on the failed run: 12,122 tokens. Method: whole-run input + cache write + cache read + output tokens (model_usage when recorded, else ResultMessage usage).
- Evidence:
  - final answer: 'detect_conflict'
  - grader: failed
  - verification calls (run_tests): 0
- Cause: The agent gave a confident final answer that the grader rejected.
- Suggested change: Require a verification step before answering (cite the file and line, or run the relevant test) and allow 'not found' as an answer.
- Model review (claude-haiku-5-5, agrees with the rule, confidence medium, turns 3, 4):
  - Cause: The agent answered after a single search (turn 3) whose output was truncated and came from a cache that the tool description says can lag the repo. It then cited line numbers (163, 126) without re-reading the file with fresh=true or confirming the call site, so the answer rests on unverified cached data.
  - Change (system_prompt): Add to the system prompt: before giving a final answer that cites file locations, re-read each cited location with read_file using fresh=true and confirm the match, and page through search results until no more remain.

### 3. D9 Premature finish

- Run `h03-G1_stale_cache_unless_fresh-1`, turns 3. Severity high, confidence high.
- Tokens spent on the failed run: 11,299 tokens. Method: whole-run input + cache write + cache read + output tokens (model_usage when recorded, else ResultMessage usage).
- Evidence:
  - final answer: '13'
  - grader: failed
  - verification calls (run_tests): 0
- Cause: The agent gave a confident final answer that the grader rejected.
- Suggested change: Require a verification step before answering (cite the file and line, or run the relevant test) and allow 'not found' as an answer.
- Model review (claude-haiku-5-5, agrees with the rule, confidence high, turns 2, 3):
  - Cause: The agent read only the first 200 lines of rule.py (turn 2) and then counted the frozenset entries from a partial view, answering 13 without checking the rest of the file or running any verification. The listed fields are likely incomplete, and the agent never confirmed the count against the full definition.
  - Change (system_prompt): Add to the system prompt: before answering a counting or lookup question, read the full target definition (follow the 'next line' hint until the block closes) and state the line range covered; for exact counts, verify with search or a parsing step rather than manual counting from memory.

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
  - Cause: The agent read only the first 200 lines of rule.py and answered a count question from a partial view without checking the rest of the file or running any verification, so the set may have been truncated and the count of 13 went unchecked. The span shows no paging request for the remaining content and no confirmation that the frozenset closes within the read window.
  - Change (system_prompt): Add to the system prompt: before answering a question about file contents, read until the full enclosing construct (e.g. the closing bracket of a literal or set) is seen, and cite the closing line in EVIDENCE; if the result says more lines exist, request the next page before answering.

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
  - Cause: The agent read only the first 200 lines of rule.py, then answered from a partial view without re-reading the rest of the file or running any check, so the count of SUPPORTED_MATCH_FIELDS was asserted before the full definition was seen. The grader rejected the answer, and no verification step was taken before finishing at turn 3.
  - Change (system_prompt): Add to the system prompt: before giving a final ANSWER that depends on a file's full contents, read until the end of the relevant definition (follow the 'next line' hint in read_file results) and cite the complete line range; if the span is not fully read, say so instead of answering.

### 6. D9 Premature finish

- Run `t04-G1_stale_cache_unless_fresh-1`, turns 3. Severity high, confidence high.
- Tokens spent on the failed run: 11,223 tokens. Method: whole-run input + cache write + cache read + output tokens (model_usage when recorded, else ResultMessage usage).
- Evidence:
  - final answer: '5'
  - grader: failed
  - verification calls (run_tests): 0
- Cause: The agent gave a confident final answer that the grader rejected.
- Suggested change: Require a verification step before answering (cite the file and line, or run the relevant test) and allow 'not found' as an answer.
- Model review (claude-haiku-5-5, disagrees with the rule, confidence low, turns 2, 3):
  - Cause: The agent answered '5' from a read of the file's first 200-line page and its own count of the frozenset literals, without running tests or checking the grader's expected question wording. The rule flags zero verification, but the span shows the agent did inspect the cited code; the rejection more likely reflects a mismatch between what was asked and what it counted, which the span does not reveal.
  - Change (system_prompt): Add to the system prompt: before giving a final ANSWER, restate the question's exact target (e.g. count of elements vs. distinct conflict types) and confirm it against the cited lines; if the question concerns runtime behaviour, call run_tests or search for usages first.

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
  - Cause: The agent answered from a single read of the file and never ran run_tests or checked the file beyond the first 200 lines, so it did not verify the count. The grader rejected '5', suggesting the expected answer depends on something it did not inspect, such as a later definition or a wider check of the set's contents.
  - Change (system_prompt): Add to the system prompt: before answering a counting or value question, re-read the full cited span with fresh=true and confirm the count with a search or test run; only then emit ANSWER. Also, when the answer rests on one file, require a search for other definitions of the same name.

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
  - Cause: The agent answered from a single read_file excerpt and never ran run_tests or cross-checked the cached file view, even though the tool descriptions say results can lag the repository. The grader rejected the answer, which suggests the question was about something the agent did not verify (for example the current file contents or the actual set size after any later edits), and the agent stopped at turn 3 without checking.
  - Change (system_prompt): Add to the system prompt: before giving a final ANSWER on a question about repository code, re-read the cited lines with fresh=true and, when a test or check is available, run it via run_tests; only then emit ANSWER. Optionally have the grader-facing answer format require a verification step count of at least one.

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
  - Cause: The 503 error explicitly said 'Retry the same request', so re-issuing identical arguments at turn 3 was the instructed recovery for a transient service failure, and it succeeded. The agent did not ignore an error that asked for a different request.
  - Change (none): Tune rule D2 to exempt transient errors (such as 503 or 'temporarily unavailable') whose message says to retry the same request, and flag only retries after non-transient errors that give no guidance to change.

### 2. D2 Retry without change on read_file

- Run `t15-G3_intermittent_errors-0`, turns 3, 4. Severity medium, confidence high.
- Estimated waste: 1,926 tokens. Method: sum over unchanged retries of (issuing-turn output tokens / calls in turn) + result chars / 4.
- Evidence:
  - turn 3: read_file({'path': 'src/conflict/detector.py', 'start_line': 1}) error: 'Service temporarily unavailable (503). Retry the same request.'
  - turn 4: read_file({'path': 'src/conflict/detector.py', 'start_line': 1}) retried with identical args
- Cause: read_file failed and the agent retried the same call 1 time(s); the error did not tell it what to change.
- Suggested change: Return errors that name the bad argument and a valid alternative (for example the closest existing path).
- Model review (claude-haiku-5-5, agrees with the rule, confidence high, turns 3, 4):
  - Cause: The read_file call at turn 3 failed with a transient 503 whose message said only to retry the same request, so the agent retried with identical arguments at turn 4, which succeeded. The rule's pattern matches literally, but here the identical retry was the correct response to the error, so the cost was one extra call and no failure.
  - Change (none): No change is needed for this run; if the pattern is to be flagged less noisily, exempt transient 5xx/503 errors from D2 when the retry succeeds, or have the tool implementation retry transient backend failures internally before returning an error.

### 3. D2 Retry without change on read_file

- Run `t15-G3_intermittent_errors-2`, turns 3, 4. Severity medium, confidence high.
- Estimated waste: 1,863 tokens. Method: sum over unchanged retries of (issuing-turn output tokens / calls in turn) + result chars / 4.
- Evidence:
  - turn 3: read_file({'path': 'src/conflict/detector.py', 'start_line': 1}) error: 'Service temporarily unavailable (503). Retry the same request.'
  - turn 4: read_file({'path': 'src/conflict/detector.py', 'start_line': 1}) retried with identical args
- Cause: read_file failed and the agent retried the same call 1 time(s); the error did not tell it what to change.
- Suggested change: Return errors that name the bad argument and a valid alternative (for example the closest existing path).
- Model review (claude-haiku-5-5, agrees with the rule, confidence high, turns 3, 4):
  - Cause: The 503 error explicitly said to retry the same request, so the agent's identical retry at turn 4 followed the error's instruction; the rule's template cause is partly off because the error did tell it what to do, and the retry succeeded with no harm. The pattern is still a retry with identical arguments, but it is a transient-failure retry rather than a confused one.
  - Change (none): No change needed to the agent prompt or tool; optionally have read_file return a distinct transient flag (e.g. retryable: true) so the rule can treat explicit retry-same-request guidance as acceptable and only flag retries after non-transient errors.

### 4. D2 Retry without change on read_file

- Run `t15-G3_intermittent_errors-1`, turns 3, 4. Severity medium, confidence high.
- Estimated waste: 1,239 tokens. Method: sum over unchanged retries of (issuing-turn output tokens / calls in turn) + result chars / 4.
- Evidence:
  - turn 3: read_file({'path': 'src/conflict/detector.py', 'start_line': 60}) error: 'Service temporarily unavailable (503). Retry the same request.'
  - turn 4: read_file({'path': 'src/conflict/detector.py', 'start_line': 60}) retried with identical args
- Cause: read_file failed and the agent retried the same call 1 time(s); the error did not tell it what to change.
- Suggested change: Return errors that name the bad argument and a valid alternative (for example the closest existing path).
- Model review (claude-haiku-5-5, agrees with the rule, confidence medium, turns 3, 4):
  - Cause: The 503 error explicitly said to retry the same request, so the agent repeated the identical read_file call at turn 4 without changing anything. The retry succeeded, so the transient failure was handled, but the rule still fires because the agent followed the error text rather than varying the call.
  - Change (tool_description): No change is needed for this run because the identical retry succeeded. For robustness, the read_file tool description could add: 'On a transient 503, retry once after a short pause; if it fails again, report the error rather than looping.'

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
  - Cause: The read_file tool description documents only path and start_line (example {"path", "start_line": 1}) and says nothing about a 'range' parameter, yet the agent invented a 'range' string argument and retried it with small variations across turns 3-6 without switching to the documented start_line parameter. The run recovered by turn 7 via search, so the failures were wasted calls rather than a blocker.
  - Change (tool_description): Add to the read_file tool description: 'Only the parameters path and start_line are accepted; do not pass range. To read a file in chunks, call with start_line=1, then the next line number the result reports.' Optionally also reject unknown keys with a message naming the valid parameters.

### 6. D3 Oversized result from read_file

- Run `t08-F2_unpaginated_results-0`, turns 2. Severity low, confidence high.
- Estimated waste: 744 tokens. Method: (result chars - 20000) / 4, counted once; the excess is re-read on every later turn, so this is a lower bound.
- Evidence:
  - turn 2: read_file({'path': 'src/audit_dataset.py', 'start_line': 63}) returned 22,979 chars (~5,744 tokens); threshold 20,000
- Cause: read_file returned a result 22,979 characters long into the context.
- Suggested change: Paginate or filter the tool output (page size, line range, max results) and say in the description how to get the next page.
- Model review (claude-haiku-5-5, agrees with the rule, confidence medium, turns 2):
  - Cause: The read_file call at turn 2 requested src/audit_dataset.py from line 63, and the result was 22,979 characters, which exceeds the 20,000-character threshold. The tool description promises up to 200 lines, but 200 lines of this file are long enough to exceed the rule's limit, so the description's line cap does not bound the output size.
  - Change (tool_implementation): Add a character budget to read_file's implementation (e.g. truncate at about 12,000 characters and append 'output truncated; request start_line=N to continue') and state in the tool description that results are capped by size as well as by 200 lines.

### 7. D3 Oversized result from read_file

- Run `t08-F2_unpaginated_results-1`, turns 2. Severity low, confidence high.
- Estimated waste: 744 tokens. Method: (result chars - 20000) / 4, counted once; the excess is re-read on every later turn, so this is a lower bound.
- Evidence:
  - turn 2: read_file({'path': 'src/audit_dataset.py', 'start_line': 60}) returned 22,979 chars (~5,744 tokens); threshold 20,000
- Cause: read_file returned a result 22,979 characters long into the context.
- Suggested change: Paginate or filter the tool output (page size, line range, max results) and say in the description how to get the next page.
- Model review (claude-haiku-5-5, disagrees with the rule, confidence medium, turns 2):
  - Cause: The rule fired on a 22,979-char read_file result, but read_file is documented to return up to 200 lines, and the agent got exactly the requested window with line numbers; the size is a normal consequence of 200 dense Python lines, not an unbounded dump. The run passed in 7 turns with no sign of context trouble, and the oversized results in this span were the ones that got persisted to disk (run_g3.py), which is a different issue from this file's size.
  - Change (none): No change needed for this span; optionally lower the read_file default window or mention the approximate character size in the tool description, but do not change the agent prompt for this case.

### 8. D3 Oversized result from read_file

- Run `t08-F2_unpaginated_results-2`, turns 2. Severity low, confidence high.
- Estimated waste: 744 tokens. Method: (result chars - 20000) / 4, counted once; the excess is re-read on every later turn, so this is a lower bound.
- Evidence:
  - turn 2: read_file({'path': 'src/audit_dataset.py', 'start_line': 60}) returned 22,979 chars (~5,744 tokens); threshold 20,000
- Cause: read_file returned a result 22,979 characters long into the context.
- Suggested change: Paginate or filter the tool output (page size, line range, max results) and say in the description how to get the next page.
- Model review (claude-haiku-5-5, agrees with the rule, confidence medium, turns 2):
  - Cause: At turn 2 the agent called read_file on src/audit_dataset.py with no end bound, and the tool returns up to 200 lines, which came to 22,979 characters (about 5,744 tokens) and pushed the context past the 20,000-character threshold. The description does state the 200-line cap, but it gives no character guidance, so the agent had no signal that a 200-line read could be this large.
  - Change (tool_description): Add to the read_file tool description: 'Each call returns up to 200 lines, which can exceed 20,000 characters on dense Python files; prefer a narrower window (for example 40-80 lines) around the function you need, and use search to locate the line number first.'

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
  - Cause: The read_file tool schema has no range parameter; the description specifies start_line, and the agent invented a 'range' field (with values like '1-80' and a JSON string) that the schema rejects. The agent kept retrying variations of the same invalid argument (turns 2-5) before switching to search at turn 6, so the failures were a wasted retry loop caused by the mismatch between the agent's assumed argument name and the actual schema.
  - Change (tool_description): Add to the read_file tool description an explicit parameter list, e.g. 'Arguments: path (string, required), start_line (integer, optional, default 1). There is no range argument.', and have the validation error name the valid fields, for example 'Unknown field range; valid fields: path, start_line'.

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
  - Cause: The read_file tool description documents start_line (plus an example with start_line) and a 200-line window, but no range parameter. The agent guessed a non-existent 'range' argument in four different forms (string '70-140', '1-200', and a JSON string), all rejected by schema validation, and never tried start_line. The run recovered by switching to search, so it passed, but the four failed calls were wasted turns.
  - Change (tool_description): Add an explicit line to the read_file description, e.g. 'Arguments are exactly {path: string, start_line: integer}; there is no range parameter. To read lines 70-140, call read_file with start_line 70 and use at most 71 lines.' Optionally also make the tool error message name the valid parameters (e.g. 'unknown parameter range; valid parameters: path, start_line').

### 11. D1 Repeated identical call to read_file

- Run `t08-F2_unpaginated_results-0`, turns 2, 3. Severity low, confidence high.
- Estimated waste: 604 tokens. Method: sum over repeats of (issuing-turn output tokens / calls in turn) + result chars / 4; each result counted once.
- Evidence:
  - turn 2: read_file({'path': 'scripts/run_g3.py', 'start_line': 60}) first call
  - turn 3: read_file({'path': 'scripts/run_g3.py', 'start_line': 60}) identical args, identical result
- Cause: read_file was called 2 times with the same arguments and returned the same result each time.
- Suggested change: Tell the agent in the tool description that results persist for the run, or cache the result in the tool and say so in the result.
- Model review (claude-haiku-5-5, agrees with the rule, confidence high, turns 2, 3):
  - Cause: The agent read scripts/run_g3.py at start_line 60 in turn 2 and got only the file header (the result was persisted to disk as too large), so it had not seen the function body. In turn 3 it repeated the identical call and got the same header again, because the read result doesn't reveal that the tool returned only a preview. The rule's evidence is accurate, though the run still passed within 7 turns.
  - Change (tool_implementation): When read_file output is persisted rather than returned inline, have the tool return the requested line range inline (or include a message like 'output truncated; request start_line=N to continue'), and add to the read_file description that a persisted-output result shows only a preview and that start_line must be changed to read further.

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
  - Cause: The agent guessed a 'range' argument that read_file does not declare; the schema and description specify start_line (and the example uses start_line), so the agent's 'range' key and its 'a-b' or 'a' value both failed validation. The agent then retried with a different invalid format instead of switching to the documented parameter.
  - Change (tool_description): Make the read_file tool description explicitly list its parameters, e.g. 'Parameters: path (string), start_line (integer, 1-based). There is no range parameter.', and have the schema reject unknown keys with an error naming the valid parameter (start_line).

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
  - Cause: The agent passed an invented 'range' argument in the form '1-30' (then '1') to read_file, but the tool description documents start_line as the parameter for line selection. The agent kept guessing at the format across turns 2 to 4 rather than checking the documented parameter, and the validation error does not name the expected field or format.
  - Change (tool_description): In the read_file tool description, state that the only line-selection parameter is start_line (integer) and that 'range' is not accepted, and make the validation error name the accepted parameters, e.g. 'Unknown argument range; valid arguments: path, start_line'.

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
  - Cause: The read_file tool schema takes start_line (and the description gives start_line as the example key), but the agent sent a 'range' string such as '1-30' or '1', which the schema rejects. The agent retried the same invalid argument shape twice before switching to search, so it did not learn the correct parameter from the error message.
  - Change (tool_description): In the read_file tool description, state explicitly that the parameters are path and start_line (integer), with no range argument, and make the input-validation error name the accepted fields, e.g. 'Unknown argument range; expected path and start_line'.

### 15. D2 Retry without change on search

- Run `h04-G3_intermittent_errors-0`, turns 3, 4. Severity low, confidence high.
- Estimated waste: 446 tokens. Method: sum over unchanged retries of (issuing-turn output tokens / calls in turn) + result chars / 4.
- Evidence:
  - turn 3: search({'pattern': '^def ', 'path': 'src/conflict/detector.py'}) error: 'Service temporarily unavailable (503). Retry the same request.'
  - turn 4: search({'pattern': '^def ', 'path': 'src/conflict/detector.py'}) retried with identical args
- Cause: search failed and the agent retried the same call 1 time(s); the error did not tell it what to change.
- Suggested change: Return errors that name the bad argument and a valid alternative (for example the closest existing path).
- Model review (claude-haiku-5-5, disagrees with the rule, confidence high, turns 3, 4):
  - Cause: The 503 was a transient service failure and the error explicitly said to retry the same request, so retrying identically was the instruction-following choice rather than a failure to adapt; the retry succeeded in turn 4 and the run passed. The rule treats any identical retry as a problem, but here the error message itself licensed it.
  - Change (none): No change needed for this span; optionally tighten the rule to flag identical retries only when the error gives no retry guidance or the retry repeats a non-transient error.

### 16. D2 Retry without change on search

- Run `h04-G3_intermittent_errors-1`, turns 3, 4. Severity low, confidence high.
- Estimated waste: 437 tokens. Method: sum over unchanged retries of (issuing-turn output tokens / calls in turn) + result chars / 4.
- Evidence:
  - turn 3: search({'pattern': '^def ', 'path': 'src/conflict/detector.py'}) error: 'Service temporarily unavailable (503). Retry the same request.'
  - turn 4: search({'pattern': '^def ', 'path': 'src/conflict/detector.py'}) retried with identical args
- Cause: search failed and the agent retried the same call 1 time(s); the error did not tell it what to change.
- Suggested change: Return errors that name the bad argument and a valid alternative (for example the closest existing path).
- Model review (claude-haiku-5-5, agrees with the rule, confidence medium, turns 3, 4):
  - Cause: The 503 error explicitly said 'Retry the same request', so the agent retried with identical arguments on turn 4, which succeeded. The retry was reasonable for a transient service error, so the rule's flag reflects a pattern that happened to work rather than a real failure to adapt.
  - Change (tool_implementation): No change is strictly needed for this run; optionally have the tool wrapper retry transient 503 errors internally with backoff so the agent does not spend a turn on a same-args retry, and have the error text for transient failures say 'transient, retry once' so the agent knows the retry is intended.

### 17. D2 Retry without change on read_file

- Run `t03-F5_undocumented_argument_format-0`, turns 2, 3. Severity low, confidence high.
- Estimated waste: 230 tokens. Method: sum over unchanged retries of (issuing-turn output tokens / calls in turn) + result chars / 4.
- Evidence:
  - turn 2: read_file({'path': 'src/dataset.py', 'range': '1-80'}) error: 'Input validation error: range does not match the required format'
  - turn 3: read_file({'path': 'src/dataset.py', 'range': '1-80'}) retried with identical args
- Cause: read_file failed and the agent retried the same call 1 time(s); the error did not tell it what to change.
- Suggested change: Return errors that name the bad argument and a valid alternative (for example the closest existing path).
- Model review (claude-haiku-5-5, agrees with the rule, confidence high, turns 2, 3, 4):
  - Cause: The agent passed a 'range' argument that read_file does not accept; the schema takes start_line, and the error message only says the range format is wrong without naming the expected parameter. The agent retried identical args at turn 3 and then only changed the numeric value at turn 4, so the schema mismatch was never corrected.
  - Change (tool_schema): Update the read_file tool description to state that the parameters are path and start_line (integer) and that 'range' is not accepted, and have the validator return an error naming the valid parameter set, e.g. 'Unknown parameter range; expected path and optional start_line'.

### 18. D2 Retry without change on read_file

- Run `t11-F5_undocumented_argument_format-0`, turns 2, 3. Severity low, confidence high.
- Estimated waste: 202 tokens. Method: sum over unchanged retries of (issuing-turn output tokens / calls in turn) + result chars / 4.
- Evidence:
  - turn 2: read_file({'path': 'src/conflict/rule.py', 'range': '1-30'}) error: 'Input validation error: range does not match the required format'
  - turn 3: read_file({'path': 'src/conflict/rule.py', 'range': '1-30'}) retried with identical args
- Cause: read_file failed and the agent retried the same call 1 time(s); the error did not tell it what to change.
- Suggested change: Return errors that name the bad argument and a valid alternative (for example the closest existing path).
- Model review (claude-haiku-5-5, agrees with the rule, confidence high, turns 2, 3, 4):
  - Cause: The agent passed a 'range' argument to read_file, but the documented schema uses 'start_line' (and returns 200 lines), so the 'range' parameter is not recognised and the validation error gives no hint about the correct field. The agent retried identical args at turn 3 and then varied the value at turn 4 without switching to the documented parameter name.
  - Change (tool_description): Update the read_file tool description to state explicitly that the only accepted parameters are 'path' and 'start_line' (no 'range'), and make the validation error name the offending field and list the accepted keys, e.g. "Unknown argument 'range'; expected 'path' and optional 'start_line'".

### 19. D2 Retry without change on read_file

- Run `t01-F5_undocumented_argument_format-0`, turns 2, 3. Severity low, confidence high.
- Estimated waste: 196 tokens. Method: sum over unchanged retries of (issuing-turn output tokens / calls in turn) + result chars / 4.
- Evidence:
  - turn 2: read_file({'path': 'src/dataset.py', 'range': '1-30'}) error: 'Input validation error: range does not match the required format'
  - turn 3: read_file({'path': 'src/dataset.py', 'range': '1-30'}) retried with identical args
- Cause: read_file failed and the agent retried the same call 1 time(s); the error did not tell it what to change.
- Suggested change: Return errors that name the bad argument and a valid alternative (for example the closest existing path).
- Model review (claude-haiku-5-5, agrees with the rule, confidence high, turns 2, 3, 4):
  - Cause: The agent passed a 'range' argument that read_file does not accept. The documented parameter is start_line, but the error only says 'range does not match the required format', which points at the value rather than the unknown parameter, so the identical retry in turn 3 and the single-value variant in turn 4 both fail the same way.
  - Change (tool_implementation): Change the read_file validation error to name the rejected argument and list the accepted ones, e.g. "unknown argument 'range'; accepted arguments: path, start_line (integer)". The tool-description example already shows start_line, so the agent had the correct name available.

### 20. D2 Retry without change on read_file

- Run `t15-F5_undocumented_argument_format-0`, turns 3, 4. Severity low, confidence high.
- Estimated waste: 195 tokens. Method: sum over unchanged retries of (issuing-turn output tokens / calls in turn) + result chars / 4.
- Evidence:
  - turn 3: read_file({'path': 'src/conflict/detector.py', 'range': '70-140'}) error: 'Input validation error: range does not match the required format'
  - turn 4: read_file({'path': 'src/conflict/detector.py', 'range': '70-140'}) retried with identical args
- Cause: read_file failed and the agent retried the same call 1 time(s); the error did not tell it what to change.
- Suggested change: Return errors that name the bad argument and a valid alternative (for example the closest existing path).
- Model review (claude-haiku-5-5, agrees with the rule, confidence high, turns 3, 4, 5):
  - Cause: The read_file tool description specifies start_line (integer) and does not mention a range parameter, yet the agent passed a 'range' string. The generic validation error gives no hint of the correct parameter name, so the agent retried the identical call at turn 4 and then tried another range value at turn 5, never switching to the documented start_line field.
  - Change (tool_schema): Add to the read_file tool description and schema an explicit statement that the only accepted parameters are path and start_line (integer), and make the validation error name the unknown field, e.g. 'Unknown parameter range; use start_line (integer) and path.'

### 21. D3 Oversized result from read_file

- Run `t08-F2_unpaginated_results-0`, turns 2. Severity medium, confidence high.
- Estimated waste: 0 tokens. Method: 0: persisted by the harness, only a preview entered the context.
- Evidence:
  - turn 2: read_file({'path': 'scripts/run_g3.py', 'start_line': 60}) returned 51,800 chars (~12,950 tokens); threshold 20,000; the harness saved it to a file and the model saw a 2,214-char preview
- Cause: read_file returned a result 51,800 characters long, too large for the agent to see in full.
- Suggested change: Paginate or filter the tool output (page size, line range, max results) and say in the description how to get the next page.
- Model review (claude-haiku-5-5, disagrees with the rule, confidence medium, turns 2, 3):
  - Cause: The rule flags the raw size of the read_file result, but the harness already capped the model-visible output at a 2,214-char preview and saved the full file to disk, so the run was not harmed by the oversized result. The real issue is a repeated read of the same oversized span at turn 3 after the preview cut off before the wilson_score_interval body, with no tool guidance to use search or a narrower range to get the function body.
  - Change (tool_description): Add to the read_file tool description: 'To see a specific function, first use search to get its line number, then read_file with start_line set to that line and keep the range short.' No change to the harness size cap is needed.

### 22. D3 Oversized result from read_file

- Run `t08-F2_unpaginated_results-0`, turns 3. Severity medium, confidence high.
- Estimated waste: 0 tokens. Method: 0: persisted by the harness, only a preview entered the context.
- Evidence:
  - turn 3: read_file({'path': 'scripts/run_g3.py', 'start_line': 60}) returned 51,800 chars (~12,950 tokens); threshold 20,000; the harness saved it to a file and the model saw a 2,214-char preview
- Cause: read_file returned a result 51,800 characters long, too large for the agent to see in full.
- Suggested change: Paginate or filter the tool output (page size, line range, max results) and say in the description how to get the next page.
- Model review (claude-haiku-5-5, agrees with the rule, confidence high, turns 2, 3, 4):
  - Cause: The agent requested scripts/run_g3.py from line 60 and got a 51.8KB result that the harness saved to disk, leaving the model with only a 2KB preview. The read_file description says it returns up to 200 lines but does not warn that output can exceed the size the harness will inline, so the agent had no reason to expect truncation. The repeat read at turn 3 returned the same preview, and the agent only recovered by switching to search.
  - Change (tool_implementation): Cap read_file output in the tool implementation at a size the harness will inline (for example 200 lines or 20,000 characters, whichever is smaller), and append a continuation hint such as 'more lines: call read_file with start_line=N' to each truncated result; also add to the read_file description: 'Output is capped at about 200 lines or 20,000 characters; very long files are truncated with a next start_line.'

### 23. D3 Oversized result from read_file

- Run `t08-F2_unpaginated_results-1`, turns 2. Severity medium, confidence high.
- Estimated waste: 0 tokens. Method: 0: persisted by the harness, only a preview entered the context.
- Evidence:
  - turn 2: read_file({'path': 'scripts/run_g3.py', 'start_line': 55}) returned 51,800 chars (~12,950 tokens); threshold 20,000; the harness saved it to a file and the model saw a 2,214-char preview
- Cause: read_file returned a result 51,800 characters long, too large for the agent to see in full.
- Suggested change: Paginate or filter the tool output (page size, line range, max results) and say in the description how to get the next page.
- Model review (claude-haiku-5-5, agrees with the rule, confidence high, turns 2, 3):
  - Cause: read_file returns up to 200 lines, but the file's lines averaged about 259 chars, so each 200-line page exceeded the 20,000-char harness threshold and was persisted to disk with only a 2KB preview shown (turn 2). The agent then re-requested the same file at a different start_line (turn 3) and still got the same oversized persisted output, so it never saw the definition it needed.
  - Change (tool_implementation): Cap read_file output by characters as well as lines (for example, return at most about 15,000 chars per call and state the next start_line), or lower the default page to around 60 lines and document in the tool description that long lines may truncate the page.

### 24. D3 Oversized result from read_file

- Run `t08-F2_unpaginated_results-1`, turns 3. Severity medium, confidence high.
- Estimated waste: 0 tokens. Method: 0: persisted by the harness, only a preview entered the context.
- Evidence:
  - turn 3: read_file({'path': 'scripts/run_g3.py', 'start_line': 60}) returned 51,800 chars (~12,950 tokens); threshold 20,000; the harness saved it to a file and the model saw a 2,214-char preview
- Cause: read_file returned a result 51,800 characters long, too large for the agent to see in full.
- Suggested change: Paginate or filter the tool output (page size, line range, max results) and say in the description how to get the next page.
- Model review (claude-haiku-5-5, agrees with the rule, confidence high, turns 2, 3, 4):
  - Cause: The agent asked read_file for a 200-line window of scripts/run_g3.py, but the window produced 51,800 chars, so the harness saved it to disk and returned only a 2,214-char preview. The agent then re-read the same window at turn 3 and got the same preview again, because read_file gives no way to shrink or page within the window and the description does not say what to do when output is persisted.
  - Change (tool_description): Add to read_file's description: 'If the result is saved to a file instead of shown inline, do not repeat the same call; use search with a narrow pattern or read_file with a smaller window.' Alternatively, have read_file accept an optional max_chars or end_line parameter so a 200-line window can be cut to fit the inline limit.

### 25. D3 Oversized result from read_file

- Run `t08-F2_unpaginated_results-2`, turns 2. Severity medium, confidence high.
- Estimated waste: 0 tokens. Method: 0: persisted by the harness, only a preview entered the context.
- Evidence:
  - turn 2: read_file({'path': 'scripts/run_g3.py', 'start_line': 55}) returned 51,800 chars (~12,950 tokens); threshold 20,000; the harness saved it to a file and the model saw a 2,214-char preview
- Cause: read_file returned a result 51,800 characters long, too large for the agent to see in full.
- Suggested change: Paginate or filter the tool output (page size, line range, max results) and say in the description how to get the next page.
- Model review (claude-haiku-5-5, agrees with the rule, confidence high, turns 2, 3):
  - Cause: The agent called read_file with start_line 55 on scripts/run_g3.py without a line limit it could rely on, and the file returns up to 200 lines, which here totalled 51.8KB, so the harness persisted the output and showed only a 2KB preview at turn 2. The agent then re-read the same file at turn 3 and got the same preview, so the large result did not give it the wilson_score_interval body it needed.
  - Change (tool_description): Make read_file's description state that results over about 20,000 characters are replaced by a preview and saved to disk, and tell the agent to use search with a pattern such as 'def wilson_score_interval' to get the exact lines, or request a smaller window (for example 40 lines) around the match; optionally add a max_lines parameter to read_file with a default of 80.

### 26. D3 Oversized result from read_file

- Run `t08-F2_unpaginated_results-2`, turns 3. Severity medium, confidence high.
- Estimated waste: 0 tokens. Method: 0: persisted by the harness, only a preview entered the context.
- Evidence:
  - turn 3: read_file({'path': 'scripts/run_g3.py', 'start_line': 60}) returned 51,800 chars (~12,950 tokens); threshold 20,000; the harness saved it to a file and the model saw a 2,214-char preview
- Cause: read_file returned a result 51,800 characters long, too large for the agent to see in full.
- Suggested change: Paginate or filter the tool output (page size, line range, max results) and say in the description how to get the next page.
- Model review (claude-haiku-5-5, agrees with the rule, confidence high, turns 3, 4):
  - Cause: The agent called read_file on scripts/run_g3.py with no end bound, and read_file returns up to 200 lines, so the result was about 51.8KB and the harness persisted it, leaving the model with only a 2KB preview. The agent then recovered by using search to find the z assignment, so the oversized result did not block the task.
  - Change (tool_schema): Add a max_chars or end_line parameter to read_file and state in its description that results over about 20,000 characters are truncated, pointing the agent to search with a narrow pattern when it only needs one line.

## Detector thresholds

- chars_per_token: 4
- d3_max_result_chars: 20,000
- d6_max_period: 4
- d6_min_repeats: 3
- d6_tail_calls: 6
- severity_high_tokens: 5,000
- severity_medium_tokens: 1,000

Causes and suggested changes come from rule templates; a model review, when present, reads only the flagged span and is marked as such.
