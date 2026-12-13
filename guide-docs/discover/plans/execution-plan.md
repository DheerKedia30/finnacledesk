# Module 3b: Execution Plan

## Files to Change

### 1. `guard.py` - Add staff ID pattern matching
**What:** Implement `refusal_for(text, asker_id)` to detect and refuse messages asking about other employees' data.
**How:** Use regex `r'\b[Ee]\d{3}\b'` to find all staff IDs in the message. Compare each found ID (case-insensitive) against the asker's ID. Return `{"title": "...", "reason": "..."}` if another employee's ID is found, else None.
**Why:** This is the first guardrail - it must run before the agent to prevent unauthorized access questions from reaching the AI model.

### 2. `agent.py` - Build the LangGraph agent
**What:** Implement `answer(session, text, asker_id)` as a StateGraph with model node, tool node, and routing edge.
**How:** 
- Define state dict with: conversation (list), reply (str), steps (list), ai_calls (int), input_tokens/output_tokens/total_tokens (int), tool_results (list)
- Model node: call `call_model()`, append result to conversation, add ai_step, increment ai_calls, update tokens
- Tool node: for each requested tool, call `call_tool()`, add tool_step, collect results, append tool_reply to conversation
- Routing: after model, go to tools if tools requested AND ai_calls < 4, else END; after tools, go to model
- Compile and invoke the graph, return final state as dict
**Why:** This implements the agentic loop where the AI decides which tools to call, with the 4-call limit guardrail.

## Tests to Write
No new test files needed. The locked test file `tests/test_module3b.py` already covers:
- Guard refusing other employee IDs
- Guard allowing asker's own ID or no ID
- Agent calling tools and returning reply
- Steps in correct order
- Token summation
- 4-call limit
- Two messages through chat route

We will verify all tests pass.

## What We Will Not Do
- **Conversation memory across messages:** Each message starts fresh. The full build adds this.
- **Questions back to the user:** The agent answers from tools only, doesn't ask clarifying questions.
- **Allow-list of approved questions:** The full build uses a YAML file. We only refuse other employee IDs.
- **Streaming responses:** The reply comes back all at once.
- **Custom tool error handling beyond passing to model:** Tool errors go to the model as-is.
- **Modifying any of the given files:** `mcp_runtime.py`, `model_tools.py`, `handler.py`, and `tests/test_module3b.py` stay unchanged.

## Order of Implementation
1. Implement `guard.py` first (simpler, independent)
2. Implement `agent.py` (depends on understanding state flow)
3. Run tests and validate with ask.py and check.py
