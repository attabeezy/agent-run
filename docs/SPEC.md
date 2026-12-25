# Original project spec

This is the plan the project was built from, kept as written (2026-12-25). Where the build departed from it, or a fact in it proved wrong when checked against current documentation, the README, docs/WALKTHROUGH.md and the results say so.

# agent-run-doctor

A tool and Skill that reads an agent's run history, finds where it wasted time, tokens or money or failed, proposes a fix, and proves the fix with a before-and-after evaluation.

## 1. Why this project

| Duty in the posting | What this project shows |
| --- | --- |
| Build agents, Skills and solutions with the SDK and API | An Agent SDK application plus a packaged Skill |
| Technical troubleshooting during evaluations | Diagnosis of real failing runs |
| Post-deployment optimization | Measured cost and latency reductions |
| Evaluation frameworks | A repeatable task suite with graders |
| Document best practices | A catalogue of failure patterns and their fixes |

One-line pitch: "Point it at your agent's runs. It tells you what is going wrong, what to change, and whether the change worked."

## 2. What already exists

- Anthropic's claude-api skill has a cost-optimize command that works on API code.
- Anthropic's skill-creator writes evals and benchmarks for Skills.
- Tracing products show what happened in a run.

This project's difference: it starts from run evidence (not source code), names a specific failure pattern with the turns that prove it, and verifies the fix. Read both Anthropic skills before building and say in the README how yours differs.

## 3. Scope

In scope: Python, Claude Agent SDK runs, single agent with tools, local files, command line.

Out of scope: web dashboard, hosted service, other agent frameworks, automatic edits without review, multi-agent tracing.

## 4. Inputs and outputs

Inputs:
1. Traces. Record every message from your own harness to JSONL. The SDK also exposes get_session_messages() for past sessions, but your own recorder gives a stable format.
2. Agent configuration: system prompt, tool names and descriptions, model, max_turns.
3. Optional task suite with graders.

Outputs:
- report.md: findings ranked by estimated waste, each with turn numbers, evidence and a suggested change.
- findings.json: the same data for scripts.
- compare.md: baseline against revised agent.

## 5. Architecture

recorder -> normalizer -> rule detectors -> model reviewer -> report -> eval runner -> comparison

1. Recorder: wraps the SDK query loop and writes each message, tool call, tool result, error and the final ResultMessage.
2. Normalizer: converts messages into a flat list of steps.
3. Rule detectors: plain Python, no model calls, deterministic.
4. Model reviewer: Claude reads only the flagged spans and explains cause and fix, returned as structured output.
5. Eval runner: runs the task suite for any configuration.
6. Skill: SKILL.md that tells Claude how to record, analyse, apply a fix and re-run.

Rules first, model second keeps cost low and makes findings checkable.

## 6. Data model

Step: run_id, turn, kind (model, tool_call, tool_result, error), tool_name, args_hash, result_chars, is_error, input_tokens, output_tokens, cache_read_tokens, timestamp.

Run: run_id, task_id, config_id, model, num_turns, duration_ms, cost_usd, outcome (pass, fail, budget, error), stop_reason.

Finding: detector, severity, turns, evidence, estimated_wasted_tokens, cause, suggested_change, confidence.

Take run totals from ResultMessage (model_usage, total_cost_usd, num_turns, duration_ms). Check how usage is reported per message before summing it yourself, so you do not double count.

## 7. Failure patterns

| ID | Pattern | Detection rule | Typical fix |
| --- | --- | --- | --- |
| D1 | Repeated identical call | Same tool and args hash 2 or more times with no state change | Tell the agent the result persists; cache in the tool |
| D2 | Retry without change | Error followed by the same call | Return errors that say what to change |
| D3 | Oversized tool result | Result above a size threshold | Paginate, filter, summarise |
| D4 | Wrong tool first | Call fails or is unused, then a different tool succeeds | Rewrite tool descriptions |
| D5 | Invalid arguments | Schema or validation error | Tighter schema, examples |
| D6 | Loop | Repeating sequence of calls | Stop condition, max_turns |
| D7 | Unused results | Result never referenced later (model reviewer) | Remove the tool call or clarify the goal |
| D8 | Cache misses | Low cache reads across similar runs | Keep the prompt prefix stable |
| D9 | Premature finish | Reports success while the grader fails | Require a verification step |
| D10 | Over-powered model | Simple tasks pass equally on Haiku | Change model or effort |

Start with D1, D2, D3, D5, D6 and D9. Add others only if time allows.

## 8. Test agents

Use real agents, not invented customers.

1. A repository question-answering agent over your own public repos (read, search, run tests).
2. The AgentDataset discovery and extraction flow ported to Agent SDK tools.
3. An SDN rule checker agent that calls the IBN-LLM analyzer.

One agent is enough for a first release. Two make the results convincing.

## 9. Evaluation

Two separate questions.

A. Does the doctor find real problems?
- Plant one known fault per variant (vague tool description, unpaginated result, unhelpful error, missing stop condition and so on).
- About 8 faults, several runs each, plus clean runs.
- Metrics: precision, recall, false alarms per clean run.
- Label the planted fault before running the detectors.

B. Do the fixes help?
- 15 to 20 tasks per agent with checkable answers.
- Run baseline and revised configurations at least 3 times per task.
- Metrics: pass rate, median and worst-case turns, tokens, cost, latency.
- Keep 5 tasks untouched until the final run, so fixes are not tuned to the test.
- Report regressions as well as gains.

Graders: exact match or test execution where possible. Use a model grader only for free text, and hand-check 20 of its verdicts.

## 10. Repository layout

    agent-run-doctor/
      README.md
      pyproject.toml
      src/doctor/{record,normalize,detectors,review,report,compare,cli}.py
      skills/agent-run-doctor/SKILL.md
      agents/{repo_qa,sdn_check}/
      evals/{tasks.jsonl,faults/,graders.py,run.py}
      results/
      docs/{ARCHITECTURE.md,PATTERNS.md,CASES.md}
      tests/

Commands:

    doctor record --agent repo_qa --tasks evals/tasks.jsonl
    doctor analyse runs/latest
    doctor compare runs/baseline runs/revised

## 11. Plan

| Date | Work | Done when |
| --- | --- | --- |
| Dec 24 | Test agent and recorder | 5 tasks produce JSONL |
| Dec 25 | Normalizer, D1, D2, D3 | Unit tests on saved traces pass |
| Dec 26 | D5, D6, D9 and report | report.md is readable |
| Dec 27 | Task suite and graders | Baseline runs complete |
| Dec 28 | Model reviewer and Skill | Skill runs the loop in Claude Code |
| Dec 29 | Fault injection study | Precision and recall table |
| Dec 30 | Apply fixes, held-out run | Before-and-after table |
| Dec 31 | README, cases, clean install test | A fresh clone runs the demo |

## 12. Budget (estimate, of $20)

Develop detectors on saved traces, which costs nothing. Run agents on Haiku while building. Reserve about $6 for final Sonnet runs and $2 for review and grading. Keep total near $10 to leave room for reruns. Set max_budget_usd and max_turns on every run, and measure 5 runs before launching a full sweep.

## 13. Risks

- Fixes may not improve pass rate. Report it; cost or turn reductions still count.
- Small samples are noisy. Show ranges and run counts, and avoid percentage claims from a few runs.
- Traces can contain keys or personal data. Redact before committing.
- Detectors may be tuned to your own planted faults. Include at least one unplanted real failure.

## 14. Definition of done

- One-command demo from a saved trace, no API key needed.
- Results table with run counts, models and dates.
- Three case studies: symptom, evidence, fix, outcome.
- A limitations section.
- Tests pass on a fresh clone.
