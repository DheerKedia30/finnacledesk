# Module 3b: Requirements Verification Questions

## Question 1: Staff ID pattern matching
When checking for staff IDs in the guard, should we match only the exact pattern `E` followed by digits (like E012, e012), or should we also catch variations like "employee 012" or "staff E012"?

**Options:**
A. Match only the exact pattern E followed by 3 digits (E012, e012), case-insensitive
B. Also match variations like "employee 012", "staff E012"
C. Match any sequence that looks like a staff identifier
D. Other (please describe)

**Recommended:** A
**Why:** The tests use the exact format "E012" and "e012", and the data file shows all IDs follow this pattern. Matching only this pattern is simple, reliable, and matches what the tests expect.

[Answer]: A

---

## Question 2: LangGraph state structure
What fields should the agent's state dictionary contain for passing data between nodes?

**Options:**
A. Only conversation (messages list) and reply (final text)
B. conversation, reply, steps, ai_calls, tokens, tool_results
C. conversation, reply, ai_calls, and let nodes handle their own tracking
D. Other (please describe)

**Recommended:** B
**Why:** The agent must return reply, steps (in order), ai_calls, tokens (input/output/total), and tool_results. Keeping these in state makes it easy for each node to append its work and for the final result to aggregate everything.

[Answer]: B

---

## Question 3: LangGraph routing logic
When should the routing edge send work back to the model vs ending?

**Options:**
A. End after model's final answer or after 4 AI calls; go to tools if model requested tools
B. End only after model's final answer; ignore the 4-call limit
C. End after model answer or tools complete; check limit at model node
D. Other (please describe)

**Recommended:** A
**Why:** The requirement says "stop after at most 4 AI calls". The edge must check: if the model asked for tools AND we haven't hit the limit, go to tool node. Otherwise end. This enforces the guardrail correctly.

[Answer]: A

---

## Question 4: Multiple tool calls in one turn
If the model requests multiple tools in a single response, should we call all of them before going back to the model?

**Options:**
A. Yes, call all requested tools in the tool node, return all results together
B. No, call only the first tool and ignore the rest
C. Call tools one at a time, going back to the model after each
D. Other (please describe)

**Recommended:** A
**Why:** Gemini can request multiple tools at once. The natural agentic pattern is to execute all requested tools and give the model all results in the next turn. This matches how `tool_reply()` works (it takes a list of calls and results).

[Answer]: A

---

## Question 5: Tool errors
If a tool call fails (raises an exception), should we continue the conversation or stop?

**Options:**
A. Pass the error to the model and let it respond to the user
B. Stop immediately and return an error response
C. Skip the failed tool and only return successful results
D. Other (please describe)

**Recommended:** A
**Why:** The given `tool_step()` already handles errors by showing them in steps. Passing the error to the model lets it explain the problem to the user in natural language, which is better UX than stopping.

[Answer]: A

---

## Question 6: Initial conversation format
How should we start the conversation that gets passed to the model?

**Options:**
A. Single Content with role="user" and the message text as a Part
B. System message first, then user message
C. User message with both text and timestamp
D. Other (please describe)

**Recommended:** A
**Why:** The agent docstring shows exactly this: `[types.Content(role="user", parts=[types.Part(text=text)])]`. The system instruction is configured separately in call_model, not as a conversation message.

[Answer]: A

---

## Assumptions
1. The MCP server and tools (`search_handbook`, `get_my_expense_claims`) are already working from previous modules
2. LangGraph 1.2.16 uses `StateGraph` with `.add_node()`, `.add_edge()`, `.add_conditional_edges()` and `.compile()`
3. The staff ID pattern is always one uppercase E followed by exactly 3 digits (E012, E017, etc.)
4. When a message is refused by the guard, `handler.py` already prevents any agent call, so the guard doesn't need to worry about that
5. The `asker_id` parameter is always uppercase (E012, not e012) even though users might type lowercase
6. Each AI call and each tool call gets one "What I did" step, in the order they happened
