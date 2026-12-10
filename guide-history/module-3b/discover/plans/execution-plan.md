# Execution Plan - Module 3b

## Files to Change

### 1. `guard.py`
**What changes:** Fill in `refusal_for(text, asker_id)` function.

**Implementation:**
- Use regex `\b[Ee]\d{3,4}\b` to find all staff IDs in the message text (word boundaries, case-insensitive E, 3-4 digits)
- Extract all matches and normalize to uppercase for comparison
- If any matched ID differs from the asker's ID, return `{"title": "Only your own claims", "reason": "You can only see your own expense claims. Other employees' claims are private."}`
- Otherwise return `None`

**Why this order:** The guard must work first because the agent calls it before doing anything else.

### 2. `agent.py`
**What changes:** Fill in `answer(session, text, asker_id)` function.

**Implementation:**
- Import LangGraph: `from langgraph.graph import StateGraph, END`
- Import TypedDict for state typing: `from typing import TypedDict`
- Define a `State` TypedDict with: `contents` (list), `steps` (list), `ai_calls` (int), `input_tokens` (int), `output_tokens` (int), `total_tokens` (int), `tool_results` (list), `reply` (str)
- Create three functions:
  - `model_step(state)`: Get tools from session, call the model, increment counters, append ai_step, extract reply text, append model's Content to conversation, return updated state
  - `tool_step(state)`: Extract tool calls from last conversation Content, call each tool, append tool_step for each, collect results, append tool_reply Content to conversation, return updated state
  - `should_continue(state)`: Read state - if ai_calls >= MAX_AI_CALLS or no tool calls in last model response, return END, else return "tools"
- Build the graph: add nodes for "model" and "tools", set "model" as entry point, add conditional edge from "model" via should_continue, add edge from "tools" back to "model"
- Compile and invoke with initial state
- Return the final state as a dict with the required keys

**Why this order:** The agent depends on the guard being complete so we can test the full flow.

## Tests to Write

No new test files. The locked test file `tests/test_module3b.py` already contains all the tests we need:
- Guard tests: refuses other IDs, allows own ID or no ID, makes no AI calls when refused
- Agent tests: calls tools then answers, steps in order, tokens summed, stops at 4 calls, works through chat route

We'll verify our implementation against these existing tests.

## What We Will Not Do

As specified in the module prompt, we will NOT build:
- Conversation memory across messages (the full build has this)
- Questions back to the user for clarification
- A YAML allow-list for approved questions
- Changes to any given files (`handler.py`, `model_tools.py`, `mcp_runtime.py`, `tests/test_module3b.py`)

## Work Units

This module is one unit of work with two interconnected pieces (guard and agent) that together implement the two guardrails. We'll implement both in the Code Generation Plan stage.
