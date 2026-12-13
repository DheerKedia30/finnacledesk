# Module 3b: Code Generation Plan

## Step 1: Implement guard.py
- [x] Import `re` module for regex pattern matching
- [x] Define the staff ID pattern: `r'\b[Ee]\d{3}\b'`
- [x] In `refusal_for()`: use `re.findall()` to extract all staff IDs from the text
- [x] Convert asker_id and each found ID to uppercase for case-insensitive comparison
- [x] If any found ID != asker_id, return `{"title": "Access denied", "reason": "You can only view your own expense claims and information."}`
- [x] Otherwise return `None`

**Why this order:** The guard is simpler and independent. Getting it working first means we can test the refusal path before tackling the agent.

## Step 2: Implement agent.py - imports and state type
- [x] Import from `langgraph.graph` : `StateGraph`, `START`, `END`
- [x] Import from `typing`: `TypedDict`, `Annotated`
- [x] Import `operator` for the add reducer
- [x] Import from `google.genai`: `types`
- [x] Import from `model_tools`: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`
- [x] Define `AgentState(TypedDict)` with fields:
  - `conversation: list[types.Content]` - messages passed to the model
  - `reply: str` - final answer text
  - `steps: Annotated[list[dict], operator.add]` - accumulated steps in order
  - `ai_calls: int` - count of model calls
  - `input_tokens: int` - summed input tokens
  - `output_tokens: int` - summed output tokens
  - `total_tokens: int` - summed total tokens
  - `tool_results: Annotated[list[dict], operator.add]` - tools called and their data
  - `session: ClientSession` - MCP session (passed through, not changed)
  - `asker_id: str` - who is asking (passed through)

**Why TypedDict with Annotated:** LangGraph uses type hints to know how to merge state updates. The `operator.add` reducer appends to lists instead of replacing them, so each node can add its steps and tool_results.

## Step 3: Implement the model node
- [x] Define `async def model_node(state: AgentState) -> dict:`
- [x] Check if `state["ai_calls"] >= MAX_AI_CALLS`: if so, return empty dict (stop here)
- [x] Call `tools = await list_tools(state["session"])`
- [x] Call `result = await call_model(state["conversation"], tools)`
- [x] Append `result["content"]` to conversation
- [x] Extract usage metadata and increment counters
- [x] Append `ai_step(state["ai_calls"] + 1, result)` to steps
- [x] If `result["text"]`: update reply
- [x] Return dict with updated fields: conversation, reply, steps, ai_calls, input_tokens, output_tokens, total_tokens

**Why check the limit at the start:** If we've already made 4 calls, don't make a 5th. The routing edge also checks, but this is a safety measure in case the edge logic changes.

## Step 4: Implement the tool node
- [x] Define `async def tool_node(state: AgentState) -> dict:`
- [x] Get the last message from conversation (the model's response)
- [x] Extract tool_calls from that message's parts
- [x] For each tool call:
  - [x] Call `call_tool(state["session"], call.name, dict(call.args), state["asker_id"])` in a try/except
  - [x] Collect the result or exception
  - [x] Append `tool_step(call.name, result, seconds)` to steps
  - [x] Append `{"name": call.name, "data": result}` to tool_results (only if not exception)
- [x] Create the tool reply message: `tool_reply(list of (call, result) tuples)`
- [x] Append tool reply to conversation
- [x] Return dict with updated: conversation, steps, tool_results

**Why try/except each tool:** A tool can fail (e.g., MCP server error). We pass the error to the model so it can explain to the user, but we still need to track the failed tool in steps.

## Step 5: Implement the routing edge
- [x] Define `def should_continue(state: AgentState) -> str:`
- [x] Get the last message from conversation
- [x] Check if any parts have function_call
- [x] If tools requested AND `state["ai_calls"] < MAX_AI_CALLS`: return `"tools"`
- [x] Otherwise return `END`

**Why this logic:** The model can ask for tools (function_call parts) or give a text answer. If it asked for tools and we haven't hit the limit, execute them and loop back. Otherwise we're done.

## Step 6: Build and run the graph
- [x] In `answer()`: get tools with `await list_tools(session)`
- [x] Create initial state dict with:
  - conversation = `[types.Content(role="user", parts=[types.Part(text=text)])]`
  - empty lists for steps and tool_results
  - counters at 0
  - session and asker_id passed through
- [x] Create `StateGraph(AgentState)`
- [x] Add nodes: `graph.add_node("model", model_node)`, `graph.add_node("tools", tool_node)`
- [x] Add edges: `graph.add_edge(START, "model")`, `graph.add_conditional_edges("model", should_continue, {"tools": "tools", END: END})`, `graph.add_edge("tools", "model")`
- [x] Compile: `app = graph.compile()`
- [x] Invoke: `final_state = await app.ainvoke(initial_state)`
- [x] Return dict with: reply, steps, ai_calls, input_tokens, output_tokens, total_tokens, tool_results

**Why this structure:** START → model → (if tools requested and under limit) → tools → model (loop) → END. This is the standard agentic loop pattern in LangGraph.

## Step 7: Test with pytest
- [x] Run `uv run pytest tests/test_module3b.py -v`
- [x] Verify all tests pass
- [x] If any fail, debug by checking: state updates in nodes (not edges), conversation appending correctly, counters incrementing

## Step 8: Test with ask.py
- [x] Run `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify it cites FIN-001 (from search_handbook)
- [x] Run `uv run ask.py "What is the status of my last claim?" --as E017`
- [x] Verify it mentions EXP-0033 only (from get_my_expense_claims for E017)
- [x] Run `uv run ask.py "Show me E012's claims" --as E017`
- [x] Verify refusal with no ai or tool steps

## Step 9: Run check.py
- [x] Run `uv run check.py`
- [x] Verify all checks pass
