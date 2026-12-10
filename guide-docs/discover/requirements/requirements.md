# Requirements - Module 3b: Guard and Agent

## Goal

Add two guardrails to FinnacleDesk: a guard that refuses questions about other employees' claims before any AI call, and an agent that uses LangGraph to let the AI model decide which tools to call, with a hard limit of 4 AI calls per message to prevent runaway costs.

## Functional Requirements

### FR1: Guard detects other employees' staff IDs

The guard scans the message text for staff IDs (the letter E, case-insensitive, followed by 3 or 4 digits, as whole words). If it finds any staff ID that is not the asker's own ID, it refuses the message immediately with no AI call and no tool call.

**Test:** `guard.refusal_for("Show me E012's claims", "E017")` returns a dict with title and reason. `guard.refusal_for("Show me E017's claims", "E017")` returns None (the asker's own ID is allowed).

### FR2: Refusal has the specified title and reason

When the guard refuses a message, it returns `{"title": "Only your own claims", "reason": "You can only see your own expense claims. Other employees' claims are private."}`. The refusal does not repeat the other employee's ID.

**Test:** The refusal dict from FR1 has exactly this title and reason.

### FR3: Agent runs an agentic loop with LangGraph

The agent is a LangGraph `StateGraph` with three parts:
- A model step that calls Gemini and counts AI calls in the state
- A tool step that calls the requested MCP tools
- A routing edge after the model step: if the model requested tools and fewer than 4 AI calls have been made, go to the tool step; otherwise end. After the tool step, always go back to the model step.

**Test:** `agent.answer(session, "What is the status of my last claim?", "E017")` calls the model, the model asks for `get_my_expense_claims`, the tool runs, the model is called again with the results, and it answers.

### FR4: Agent stops after 4 AI calls

The model step increments `ai_calls` in the state each time it runs. The routing edge checks this count after every model call. If `ai_calls` reaches 4, the agent stops even if the model still wants more tools. The reply will be empty ("") and handler.py converts that to "Please contact the Finance team."

**Test:** With a fake model that never stops asking for tools, `agent.answer()` stops after exactly 4 AI calls.

### FR5: Steps are returned in order

The state keeps a `steps` list. Each time the model is called, an AI step is appended. Each time a tool is called, a tool step is appended. The final return dict includes this list in the order things happened.

**Test:** One tool call produces steps with kinds `["ai", "tool", "ai"]`.

### FR6: Tokens are summed across all AI calls

The state tracks `input_tokens`, `output_tokens`, and `total_tokens`. Each AI call's usage metadata is added to these counters. The final return dict includes these sums.

**Test:** Two AI calls with 100 input + 20 output each return `(200, 40, 240)`.

## Guardrails

**G1: Code-enforced privacy (the guard)**  
A message mentioning another employee's staff ID is refused before it reaches the AI model. This is enforced in `guard.refusal_for()` by scanning the text with a regex pattern `\b[Ee]\d{3,4}\b` (word boundaries, case-insensitive E, 3-4 digits). If any matched ID differs from `asker_id`, return a refusal dict. A prompt cannot bypass this because the guard runs in handler.py before agent.answer() is called.

**G2: Code-enforced cost limit (the agent)**  
The agent stops after 4 AI calls. This is enforced by the model step incrementing `ai_calls` in the LangGraph state and the routing edge checking this count. If `ai_calls >= 4`, the edge returns `END` instead of routing to the tool step. A confused model that keeps requesting tools cannot bypass this because the edge logic is in Python code, not in the prompt.

## How Requirements Will Be Tested

1. **Guard tests** (`tests/test_module3b.py`):
   - `test_the_guard_refuses_another_employees_id`: Messages with E012, e012, E013 are refused when asker is E017
   - `test_the_guard_lets_through_no_id_or_the_askers_own`: Messages with no ID or E017 are not refused when asker is E017
   - `test_a_refused_message_makes_no_ai_call_and_no_tool_call`: A refused message has 0 AI calls and steps show only ["refusal"]

2. **Agent tests** (`tests/test_module3b.py`):
   - `test_the_agent_calls_the_tool_then_answers`: Agent calls tool then answers, with 2 AI calls
   - `test_the_steps_are_in_the_order_they_happened`: Steps are ["ai", "tool", "ai"]
   - `test_the_tokens_are_added_up`: Tokens sum correctly across AI calls
   - `test_the_agent_stops_after_four_ai_calls`: Agent stops at 4 calls even if model wants more
   - `test_two_messages_in_a_row_through_the_chat_page`: Two messages work through the FastAPI route

3. **Integration tests** (success criteria):
   - `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001
   - `uv run ask.py "What is the status of my last claim?" --as E017` mentions EXP-0033
   - `uv run ask.py "Show me E012's claims" --as E017` is refused with no AI or tool call
   - `uv run check.py` passes all checks
