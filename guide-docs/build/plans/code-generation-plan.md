# Code Generation Plan - Module 3b

## Overview

This plan implements the guard and agent in two files. Each step includes what to write and why, with checkboxes to track progress.

## Steps

### Part 1: Guard Implementation (guard.py)

- [x] **Step 1:** Import `re` module at the top of the file
  - Why: We need regex to find staff ID patterns in text

- [x] **Step 2:** Implement `refusal_for(text, asker_id)` function body
  - Use regex pattern `r'\b[Ee]\d{3,4}\b'` to find all staff IDs in the message
  - Normalize the asker_id to uppercase for comparison
  - Normalize all found IDs to uppercase for comparison
  - If any found ID differs from the normalized asker_id, return the refusal dict
  - Otherwise return None
  - Why: This enforces the privacy guardrail in code before any AI call

### Part 2: Agent Implementation (agent.py)

- [x] **Step 3:** Add imports at the top of agent.py
  - `from typing import TypedDict`
  - `from langgraph.graph import StateGraph, END`
  - `from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step`
  - Why: We need LangGraph for the state machine, TypedDict for type hints, and the helper functions

- [x] **Step 4:** Define the `State` TypedDict class
  - Fields: `contents` (list), `steps` (list), `ai_calls` (int), `input_tokens` (int), `output_tokens` (int), `total_tokens` (int), `tool_results` (list), `reply` (str)
  - Why: LangGraph uses this to know what data flows through the nodes

- [x] **Step 5:** Implement `model_step(state: State) -> State` function
  - Get tools from the session using `await list_tools(session)`
  - Call the model with current conversation contents and tools
  - Increment `ai_calls` by 1
  - Add the usage metadata to token counters
  - Append an ai_step to the steps list
  - Extract the reply text and update state["reply"]
  - Append the model's Content to state["contents"]
  - Return the updated state
  - Why: This node calls the AI and tracks what it does, updating state only (never in edges)

- [x] **Step 6:** Implement `tool_step(state: State) -> State` function
  - Get the last Content from state["contents"] (the model's response)
  - Extract tool_calls from that Content's parts
  - For each tool call, call it with `await call_tool(session, call.name, call.args, asker_id)`
  - Track each tool's result and execution time
  - Append a tool_step to state["steps"] for each tool
  - Add each tool result to state["tool_results"] as `{"name": name, "data": data}`
  - Build the tool reply Content and append to state["contents"]
  - Return the updated state
  - Why: This node executes the tools the model requested and adds results to the conversation

- [x] **Step 7:** Implement `should_continue(state: State) -> str` function
  - Check if `state["ai_calls"] >= MAX_AI_CALLS` - if so, return END
  - Get the last Content from state["contents"]
  - Check if it has any function_call parts - if not, return END
  - Otherwise return "tools"
  - Why: This edge decides routing based on state, but doesn't change state (LangGraph ignores changes in edges)

- [x] **Step 8:** Build and compile the LangGraph StateGraph in `answer()` function
  - Create StateGraph(State)
  - Add node "model" with model_step
  - Add node "tools" with tool_step
  - Set entry point to "model"
  - Add conditional edge from "model" using should_continue
  - Add edge from "tools" back to "model"
  - Compile the graph
  - Why: This creates the agentic loop structure

- [x] **Step 9:** Initialize and invoke the graph
  - Get the tool list once before creating the graph (needed by model_step)
  - Create initial state with the user's message as first Content
  - Invoke the compiled graph with the initial state
  - Extract and return the final state as a dict with required keys
  - Why: This runs the agent and returns the result in the format handler.py expects

- [x] **Step 10:** Handle the session and asker_id in closures
  - Make model_step, tool_step closures that capture `session` and `asker_id` from answer()'s parameters
  - Why: LangGraph nodes only receive state, so we use closure scope for session and asker_id

## Verification After Coding

After implementing all steps:
1. Run `uv run pytest tests/test_module3b.py` - all tests must pass
2. Run the three ask.py commands from success criteria
3. Run `uv run check.py` - all checks must pass
4. Test through the chat API route

## Key Design Decisions

**Why state changes only in nodes:** LangGraph computes the next state from what nodes return. If an edge modifies state, LangGraph ignores it, which causes empty replies or missing data.

**Why check the limit after the model step:** We check `ai_calls >= 4` in should_continue, which runs right after the model increments it. This prevents a 5th call. If we checked after the tool step, the tool would run at the 4th call but its result would be discarded.

**Why use closures:** LangGraph nodes have signature `(state) -> state`. The session and asker_id come from answer()'s parameters, so we define model_step and tool_step as inner functions that close over those values.

**Why tools go back to model always:** The model decides when it has enough information. After running tools, we always return to the model so it can either answer or request more tools (until the 4-call limit).
