# Module 3b: Requirements

## Goal
Add two guardrails to FinnacleDesk: a guard that refuses questions about other employees' data before any AI call, and an agent that calls tools through the AI model but stops after 4 calls to prevent runaway loops.

## Functional Requirements

### FR1: Guard against unauthorized data access
The guard (`guard.refusal_for()`) checks the message text for staff IDs in the pattern E followed by 3 digits (case-insensitive: E012, e012). If the message contains any staff ID other than the asker's own, return a refusal dict with a title and reason. Otherwise return None to allow the message through.

**Test:** `uv run ask.py "Show me E012's claims" --as E017` returns a refusal. The steps show no AI call and no tool call. `uv run ask.py "What is the status of my last claim?" --as E017` goes through (mentions only EXP-0033).

### FR2: Agent loop with tool calling
The agent (`agent.answer()`) is a LangGraph StateGraph with three parts:
- **Model node:** calls `call_model()` with the conversation and tools, appends the AI step, updates tokens
- **Tool node:** calls each tool the model requested, appends tool steps, adds tool results to conversation
- **Routing edge:** after model, goes to tools if model requested any AND fewer than 4 AI calls made; otherwise ends. After tools, always goes back to model.

The agent returns the model's final reply, the steps in order (each AI call and each tool call), the summed token counts, and the tool results.

**Test:** `uv run pytest tests/test_module3b.py` passes all tests. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001. The test suite checks the agent calls tools, tracks steps in order, sums tokens, and stops after 4 AI calls even if the model keeps requesting tools.

## Guardrails

### G1: Refuse other employees' data in code
The guard runs in `handler.py` before `agent.answer()` is called. A message naming another employee's ID never reaches the AI model or any tool. This guardrail is enforced in code with a regex pattern match, so it cannot be bypassed by prompt manipulation.

**How code enforces it:** `guard.refusal_for()` uses a case-insensitive regex `r'\b[Ee]\d{3}\b'` to find all staff IDs in the message text. If any ID found is not the asker's ID (case-insensitive comparison), return a refusal dict. `handler.py` returns the refusal immediately, never calling the agent.

**Test:** `uv run ask.py "Show me E012's claims" --as E017` is refused. The response steps list shows only `"kind": "refusal"`, no AI call and no tool call.

### G2: Stop after 4 AI calls
A confused or looping model must not make unlimited API calls. The agent stops after at most 4 calls to `call_model()`, even if the model keeps requesting tools.

**How code enforces it:** The agent's state includes an `ai_calls` counter. Each time the model node runs, it increments this counter. The routing edge checks: if `ai_calls >= 4`, go to END even if tools were requested. The model node also checks: if `ai_calls >= MAX_AI_CALLS` at the start, skip calling the model and go straight to END.

**Test:** The test `test_the_agent_stops_after_four_ai_calls` uses a fake model that requests tools 100 times. The agent makes at most 4 AI calls and then stops.

## How Requirements Will Be Tested

| Requirement | Test Method | Expected Outcome |
|-------------|-------------|------------------|
| FR1: Guard | `pytest` test, ask.py with E017 asking about E012 | Refusal returned, no AI/tool in steps |
| FR2: Agent | `pytest` suite including order, tokens, limit | All tests pass |
| G1: Code refusal | ask.py cross-employee query, check steps | Refusal step only, no ai/tool steps |
| G2: 4-call limit | `pytest` test with model that never stops | Agent stops after 4 AI calls |
| Integration | ask.py meal limit (E012), last claim (E017) | FIN-001 cited, EXP-0033 mentioned |
| Integration | POST /api/chat with two messages in a row | Both succeed (second gets new MCP connection) |
| Code quality | `uv run check.py` | All checks pass |
