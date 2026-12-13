# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1. 
Module 1 : Architecture: Inner function with @retry handles API calls and retries; outer function tracks total time and converts retry exhaustion to GeminiAPIError.
Module 3a : The design separates concerns for security: the MCP server (server.py) hosts the tool and reads private data, the runtime layer (mcp_runtime.py) injects the authenticated employee ID into each request's metadata, the handler (handler.py) orchestrates the AI model's work, and the AI model (Gemini) only sees the tool's description and writes its arguments. This separation means the model can't bypass security by crafting clever arguments—it has no input field to exploit.
Module 3b : Two parts (guard + agent) because one enforces data access rules before AI sees anything, the other loops AI decisions with tool calls - separation means the security layer can't be bypassed by clever prompts.
2. 
Module 2 : How do you know the AI's answer is right? I ran the locked test suite which verifies that split_into_rules() extracts exactly 12 rules with correct boundaries, search() returns passages sorted by cosine similarity score, and found_rule_ids() filters out hallucinated rule IDs like FIN-099 that weren't in the search results.
3. 
Module 3a : The agent cannot name an employee in the tool call. This is enforced by giving get_my_expense_claims a Pydantic input model with zero fields (just pass in the class body). The model sees an empty inputSchema, so it has no parameter to populate. The tool reads asker_id from ctx.request_context.meta using getattr(), which the desk sets from the authenticated session—never from the model's output.
Module 3b : Access other employees' data (guard blocks it pre-AI), and can't make more than 4 AI calls (routing edge + model node both check the counter).
Moduel 4 : The AI cannot approve or refuse claims—only read receipts—because the decision logic is in decide_claim() pure Python code that takes parsed facts as arguments, making it immune to prompt injection since no model output flows into the decision.
4. 
Module 1 : On failure/limits: Tenacity retries automatically 3 times with exponential backoff (1s, 2s, 4s max wait); after 3 failures raises GeminiAPIError which handler.py converts to a friendly message.
5. 
Module 1 : Data to model: Only the user's message text and system instruction go to Gemini; no employee IDs, names, or history (Module 1 ignores history).
Module 3a : The model sees: (1) the tool's name and docstring describing what it returns, (2) an empty inputSchema (no parameters), and (3) the JSON result after the tool runs (the asker's claims only). It never sees asker_id, other employees' data, or the metadata object. This is correct: the model needs the tool's output to answer questions, but must not control whose data it retrieves.
6. 
Module 2 : Which data structure or algorithm does your system rely on, and why? ChromaDB's HNSW (Hierarchical Navigable Small World) index with cosine similarity, because it efficiently finds the nearest neighbors in high-dimensional embedding space, allowing semantic search over the 768-dimension Gemini vectors to retrieve relevant handbook rules in under 1 second.
Module 3b : LangGraph's Annotated[list, operator.add] reducer lets each node append its work (steps, tool results) without overwriting previous nodes' contributions, so we get chronological order automatically.
Module 4 : A set of (normalized_vendor, expense_date) tuples built once from earlier claims gives O(1) duplicate detection regardless of claim history size, versus O(n) if checking each earlier claim in a loop.
7. 
Module 1 : Cost and speed: One answer costs based on token counts (44 input + 38 output = 82 tokens in test); typical response takes 1-2 seconds including network round trip.
Module 4 : Filing RC-14 cost 1,533 Gemini tokens (about ₹0.01) in 3 seconds to read the receipt; the decision itself is instant Python with zero tokens or API calls.
8. 
Module 1 : What I built and how: Implemented call_gemini() following G.U.I.D.E. workflow: asked 6 questions about edge cases, wrote requirements with 5 FRs and 2 guardrails, planned execution (1 file, 7 steps), implemented with retry decorator, tested (6 unit tests + CLI + 7 integration checks), documented every decision in audit.md, committed with clean key check.
Module 2 : What did you build, and how did you work? I built three functions implementing RAG (retrieval-augmented generation): regex-based handbook parsing, vector similarity search, and citation validation; following the G.U.I.D.E. classroom workflow with requirements questions, execution planning, test-driven implementation, and comprehensive verification before committing.
Module 3a : I built one tool function with three parts: GetMyExpenseClaimsInput (empty Pydantic model), read_expense_claims() (CSV filter and sort), and get_my_expense_claims() (MCP tool with detailed docstring). I followed the G.U.I.D.E. classroom workflow: wrote requirements with guardrails, created an execution plan (only server.py changes), wrote a code generation plan with checkboxes, implemented and ticked each step, ran all tests (pytest, tools_check, check.py), documented results, then committed. The workflow kept me from writing code before you approved the design, and the checklist at each stage caught gaps before testing.
Module 3b : What I built: Regex guard in guard.py that pattern-matches staff IDs, and a StateGraph in agent.py with model node (calls AI), tool node (executes tools), and conditional routing edge (loops or ends based on tool requests and call limit). How I worked: G.U.I.D.E. workflow - asked requirements questions, wrote docs with checklist verification at each stage, implemented code only after you approved plans, tested with pytest + ask.py + check.py, then committed with clean working tree.
Module 4 : Built decide_claim() in claim_rules.py with three financial rules (meal limit, deadline, duplicate) following G.U.I.D.E. workflow: asked questions, wrote requirements and plans, implemented with all checks recorded, verified with 11 unit tests plus integration test, committed clean.