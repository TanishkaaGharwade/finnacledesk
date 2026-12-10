"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import StateGraph, END
from mcp import ClientSession

from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class State(TypedDict):
    """The state that flows through the LangGraph nodes."""
    contents: list[types.Content]  # The conversation history
    steps: list[dict]  # The "What I did" records
    ai_calls: int  # Number of AI calls made
    input_tokens: int  # Total input tokens
    output_tokens: int  # Total output tokens
    total_tokens: int  # Total tokens
    tool_results: list[dict]  # Tool results with name and data
    reply: str  # The final text reply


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
    # Get the available tools once at the start
    tools = await list_tools(session)
    
    # Define the model step as a closure that captures session, asker_id, and tools
    async def model_step(state: State) -> State:
        """Call the AI model and update state with the result."""
        # Call the model with the current conversation
        result = await call_model(state["contents"], tools)
        
        # Increment AI call counter
        state["ai_calls"] += 1
        
        # Add token usage
        usage = result["usage_metadata"]
        state["input_tokens"] += usage["input_tokens"]
        state["output_tokens"] += usage["output_tokens"]
        state["total_tokens"] += usage["total_tokens"]
        
        # Append the AI step to the steps list
        state["steps"].append(ai_step(state["ai_calls"], result))
        
        # Update the reply with any text from this call
        if result["text"]:
            state["reply"] = result["text"]
        
        # Append the model's Content to the conversation
        state["contents"].append(result["content"])
        
        return state
    
    # Define the tool step as a closure that captures session and asker_id
    async def tool_step_node(state: State) -> State:
        """Execute the tools the model requested and update state."""
        # Get the last Content (the model's response with tool calls)
        last_content = state["contents"][-1]
        
        # Extract tool calls from the parts
        tool_calls = [part.function_call for part in last_content.parts if part.function_call]
        
        # Execute each tool and collect results
        calls_and_results = []
        for call in tool_calls:
            start = time.time()
            try:
                result = await call_tool(session, call.name, call.args, asker_id)
                calls_and_results.append((call, result))
                # Append tool step
                state["steps"].append(tool_step(call.name, result, time.time() - start))
                # Add to tool_results
                state["tool_results"].append({"name": call.name, "data": result})
            except Exception as e:
                calls_and_results.append((call, e))
                # Append tool step with error
                state["steps"].append(tool_step(call.name, e, time.time() - start))
                # Add error to tool_results
                state["tool_results"].append({"name": call.name, "data": str(e)})
        
        # Build the tool reply Content and append to conversation
        tool_reply_content = tool_reply(calls_and_results)
        state["contents"].append(tool_reply_content)
        
        return state
    
    # Define the routing function
    def should_continue(state: State) -> str:
        """Decide whether to call tools, or end."""
        # Stop if we've reached the limit
        if state["ai_calls"] >= MAX_AI_CALLS:
            return END
        
        # Check if the last content has tool calls
        last_content = state["contents"][-1]
        has_tool_calls = any(part.function_call for part in last_content.parts if hasattr(part, 'function_call'))
        
        if has_tool_calls:
            return "tools"
        else:
            return END
    
    # Build the graph
    graph = StateGraph(State)
    graph.add_node("model", model_step)
    graph.add_node("tools", tool_step_node)
    graph.set_entry_point("model")
    graph.add_conditional_edges("model", should_continue, {"tools": "tools", END: END})
    graph.add_edge("tools", "model")
    
    # Compile the graph
    app = graph.compile()
    
    # Create initial state
    initial_state: State = {
        "contents": [types.Content(role="user", parts=[types.Part(text=text)])],
        "steps": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
        "reply": "",
    }
    
    # Run the graph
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
