# Decisions and corrections

Dated decisions for this project, kept by the lead during the build. Facts below were checked on 2026-12-23 against the claude-api skill (model table cached 2026-11-03), the Agent SDK Python reference (code.claude.com/docs/en/agent-sdk/python), PyPI and the OpenRouter models API. How the work was organised is in [PROCESS.md](PROCESS.md); what happened when is in [BUILD_LOG.md](BUILD_LOG.md).

## Verified facts

| Fact | Value | Source |
| --- | --- | --- |
| Haiku 5.5 | `claude-haiku-5-5`, $0.10 in / $0.50 out per MTok (prompts up to 100K tokens; $0.50 / $2.50 above). Cache read $0.01 per MTok, 5-minute cache write 1.25x input | claude-api skill |
| Sonnet 5.5 | `claude-sonnet-5-5`, $2 / $10 per MTok, cache read $0.10 per MTok (not 0.1x input) | claude-api skill |
| Opus 5.5 | `claude-opus-5-5`, $4 / $20 per MTok. Not used | claude-api skill |
| Haiku 4.5 | `claude-haiku-4-5`, $1 / $5. On OpenRouter as `anthropic/claude-haiku-4.5` at the same price | claude-api skill, OpenRouter API |
| Agent SDK | `claude-agent-sdk` 0.2.204, Python >= 3.10 | PyPI |
| Anthropic SDK | `anthropic` 2.25.0, Python >= 3.10 | PyPI |
| ResultMessage fields | subtype, duration_ms, duration_api_ms, is_error, num_turns, session_id, stop_reason, total_cost_usd, usage, result, structured_output, model_usage, permission_denials, errors, api_error_status, uuid, terminal_reason | Agent SDK reference |
| ResultMessage.subtype | success, error_during_execution, error_max_turns, error_max_budget_usd, error_max_structured_output_retries | same |
| ClaudeAgentOptions | max_turns, max_budget_usd (a client-side cost estimate), model, system_prompt, allowed_tools, permission_mode, can_use_tool, hooks, mcp_servers, output_format | same |
| AssistantMessage | content, model, usage (per message), message_id (several messages from one turn share it), stop_reason | same |
| Custom tools | `@tool(name, description, input_schema)` with `create_sdk_mcp_server(name, version, tools)`; tool names `mcp__<server>__<tool>` | same |
| Minimum cacheable prefix | 512 tokens on Haiku 5.5 and Sonnet 5.5 | claude-api skill |

## API behaviour that shaped the code

- Haiku 5.5 and Sonnet 5.5 think by default. `thinking: {type: "disabled"}` returns a 400 on Sonnet 5.5 (use `{type: "between_tools"}` at effort high or below); on Haiku 5.5 it is accepted only at effort low, medium or high. Code reads content blocks by type, never `content[0].text`, and sizes `max_tokens` to leave room for thinking.
- Non-default `temperature`, `top_p` or `top_k` return a 400 on Haiku 5.5 and Sonnet 5.5. Assistant prefill returns a 400 on all current models. Forced `tool_choice` (`any` or `tool`) returns a 400 on Sonnet 5.5 and Opus 5.5 but is accepted on Haiku 5.5.
- Structured outputs use `output_config: {format: ...}` (`output_format` is deprecated) or `client.messages.parse()`; strict tools use `strict: true`.
- Agent SDK runs default to the Claude Code system prompt and built-in tools, which adds a large prefix to every run. Test agents here use a custom `system_prompt` string and only their own MCP tools, so cost per run stays small and the configuration is what the docs claim.

## Spec corrections

1. (spec sec. 6) Per-message usage: each AssistantMessage carries usage, and several messages from one API turn share a message_id. Usage is summed per unique message_id, never per message; run totals come from ResultMessage. A unit test checks the per-message sum against ResultMessage.usage.
2. (spec, all live runs) Found in real traces on 2026-12-23: per-message `output_tokens` are streaming snapshots, and `ResultMessage.usage` omits about 1,240 uncached input tokens per run that `model_usage` and `total_cost_usd` include. The ledger uses `model_usage`.
3. Folder and repository renamed from `agent-run-doctor` to `agent-run` at the owner's request (2026-12-23). The spec keeps its original name ([SPEC.md](SPEC.md)).

## Overlap with existing Anthropic material

- The claude-api skill's `cost-optimize` and `harness-audit` audit source code and configuration; `build-eval` and `hillclimb` build evals for an app. This project starts from recorded runs and names a failure pattern with the turns that prove it. The README says so.
- skill-creator drafts skills, runs test prompts and benchmarks skill triggering and output. It does not diagnose agent runs.
- The cookbook notebook `claude_agent_sdk/02_The_observability_agent.ipynb` was checked for overlap.

## Model choices

- Live development and the fault studies: `claude-haiku-5-5`. The single held-out run: `claude-sonnet-5-5`.
- Sonnet runs set `max_budget_usd` near $0.10 to $0.30 per run.

## Decisions

- 2026-12-23: the 5 held-out tasks (t02, t06, t12, t14, t17) are kept out of all development and run once, at the end, on Sonnet. They were never rerun after results were seen.
- 2026-12-23: fault labels are committed before any fault-study run and never edited. Where recall is partly true by construction (F2 and F5), scoring is reported both ways and the circularity is stated.
- 2026-12-23: a real data defect in the ibn-llm subject (`data/ibnbench/FlowConflict-ODL.csv` hashes differently from the hash pinned in `src/dataset.py`) is used as an unplanted real failure (task t14). The subject repository is not modified.
- 2026-12-24: after the baseline hit its ceiling (39 of 39), 5 harder development tasks were added and a second fault study was designed, with labels and per-run rules committed before any run. The held-out set was not touched.
- 2026-12-24: the live model reviewer's verdicts are checked by the builder agent, not a human, and labelled that way. The spec's human check of 20 verdicts was not done.
- 2026-12-25: the fix-and-verify evaluation (Eval B) targets G1, the one second-study fault that changed outcomes. G3's pattern calls for a change to the D2 rule rather than to the agent; that rule change was not made, because choosing it after seeing G3 would be post hoc.
- 2026-12-25: live work frozen after the held-out run.
- 2026-12-25: release-check fixes. The redactor now also covers Claude Code's dash-encoded project folder paths; cache-read prices in estimates are per model.
