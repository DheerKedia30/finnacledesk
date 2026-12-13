"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import operator
import time
from typing import Annotated, TypedDict

from google.genai import types
from langgraph.graph import END, START, StateGraph
from mcp import ClientSession

from model_tools import ai_step, call_model, call_tool, list_tools, tool_reply, tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """State passed between nodes in the agent graph."""
    conversation: list[types.Content]  # messages to/from the model
    reply: str  # final answer text
    steps: Annotated[list[dict], operator.add]  # "What I did" steps, appended in order
    ai_calls: int  # count of model calls
    input_tokens: int  # summed input tokens
    output_tokens: int  # summed output tokens
    total_tokens: int  # summed total tokens
    tool_results: Annotated[list[dict], operator.add]  # tools called and their data
    session: ClientSession  # MCP session (passed through)
    asker_id: str  # who is asking (passed through)


async def model_node(state: AgentState) -> dict:
    """Call the AI model with the conversation and available tools.
    
    Returns updated state with:
    - conversation: appends the model's response
    - reply: updates if model gave text
    - steps: appends the AI step
    - ai_calls: increments by 1
    - tokens: adds this call's token counts
    """
    # Safety check: don't exceed the call limit
    if state["ai_calls"] >= MAX_AI_CALLS:
        return {}
    
    # Get available tools and call the model
    tools = await list_tools(state["session"])
    result = await call_model(state["conversation"], tools)
    
    # Build updated conversation with the model's response
    updated_conversation = state["conversation"] + [result["content"]]
    
    # Track this AI call
    new_ai_calls = state["ai_calls"] + 1
    new_steps = [ai_step(new_ai_calls, result)]
    
    # Update token counters
    usage = result["usage_metadata"]
    new_input = state["input_tokens"] + usage["input_tokens"]
    new_output = state["output_tokens"] + usage["output_tokens"]
    new_total = state["total_tokens"] + usage["total_tokens"]
    
    # Update reply if the model gave text
    new_reply = result["text"] if result["text"] else state["reply"]
    
    return {
        "conversation": updated_conversation,
        "reply": new_reply,
        "steps": new_steps,
        "ai_calls": new_ai_calls,
        "input_tokens": new_input,
        "output_tokens": new_output,
        "total_tokens": new_total,
    }


async def tool_node(state: AgentState) -> dict:
    """Execute all tools the model requested.
    
    Returns updated state with:
    - conversation: appends tool results message
    - steps: appends a step for each tool call
    - tool_results: appends data from successful tools
    """
    # Get the model's last message (which contains tool requests)
    last_message = state["conversation"][-1]
    
    # Extract all tool calls from the message
    tool_calls = [part.function_call for part in last_message.parts if part.function_call]
    
    # Execute each tool
    calls_and_results = []
    new_steps = []
    new_tool_results = []
    
    for call in tool_calls:
        start = time.time()
        try:
            # Call the tool through MCP, passing who is asking
            result = await call_tool(state["session"], call.name, dict(call.args), state["asker_id"])
            calls_and_results.append((call, result))
            
            # Track successful tool calls
            new_tool_results.append({"name": call.name, "data": result})
        except Exception as error:
            # Tool failed, but we still tell the model about it
            calls_and_results.append((call, error))
            result = error
        
        # Add this tool's step (handles both success and error)
        seconds = round(time.time() - start, 2)
        new_steps.append(tool_step(call.name, result, seconds))
    
    # Create the message that gives the model the tool results
    tool_message = tool_reply(calls_and_results)
    updated_conversation = state["conversation"] + [tool_message]
    
    return {
        "conversation": updated_conversation,
        "steps": new_steps,
        "tool_results": new_tool_results,
    }


def should_continue(state: AgentState) -> str:
    """Decide whether to call tools or end.
    
    Routes to:
    - "tools" if the model requested tools AND we haven't hit the call limit
    - END otherwise (model gave final answer, or we hit the limit)
    """
    # Check if the model's last message has tool requests
    last_message = state["conversation"][-1]
    has_tool_calls = any(part.function_call for part in last_message.parts)
    
    # Only continue to tools if we have requests and haven't hit the limit
    if has_tool_calls and state["ai_calls"] < MAX_AI_CALLS:
        return "tools"
    
    return END


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    # Build the initial state
    initial_state = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "reply": "",
        "steps": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
        "session": session,
        "asker_id": asker_id,
    }
    
    # Build the graph: START → model → (conditional) → tools → model (loop) or END
    graph = StateGraph(AgentState)
    
    # Add the two nodes
    graph.add_node("model", model_node)
    graph.add_node("tools", tool_node)
    
    # Add edges: start at model, route based on whether tools were requested
    graph.add_edge(START, "model")
    graph.add_conditional_edges(
        "model",
        should_continue,
        {"tools": "tools", END: END}
    )
    graph.add_edge("tools", "model")  # after tools, go back to model
    
    # Compile and run
    app = graph.compile()
    final_state = await app.ainvoke(initial_state)
    
    # Return the result in the expected format
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
