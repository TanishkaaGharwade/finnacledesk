# Audit Trail - Module 3b

## Start, 2026-12-10T14:29:54Z
**Student said:**
```
Act as a careful Python engineer pairing with me. I am a student learning how AI agents work, so explain your choices in plain words as you go.

FinnacleDesk is a Finance help desk that runs on my laptop. Its chat page sends every message to `handle(message, asker)` in `handler.py`. In part 3a I added the MCP tool `get_my_expense_claims`; the MCP server also has `search_handbook` from Module 2.

In this part the desk gets an agent: a small loop in which the AI model decides which tool to call, the desk calls it, and the model answers from what the tool returned. Two guardrails matter, and both must be enforced in code, because a prompt can be talked out of a rule and code cannot:

- a question about another employee's claims is refused before any AI call, so nothing about it ever reaches the model;

- the agent stops after 4 AI calls for one message, so a confused model can't loop and spend money.

These files are given and already work. Read them before you plan, and use them as they are:

- `mcp_runtime.py`: runs one message's work with a fresh MCP connection, in its own event loop. Call it as `handler.py` already does; don't open connections yourself.

- `model_tools.py`: `list_tools(session)` lists the MCP server's tools; `call_model(contents, tools)` makes one traced Gemini call that can request tools, and returns Gemini's own reply to keep in the conversation; `call_tool(session, name, arguments, asker_id)` calls an MCP tool with the asker in `_meta`; `tool_reply()` turns tool results into Gemini's next message; `ai_step()` and `tool_step()` make the "What I did" lines.

- `handler.py`: already calls `guard.refusal_for(text, asker_id)` first, then `agent.answer(session, text, asker_id)`. You fill those two functions.

- `tests/test_module3b.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

Fill the two empty functions:

1. `guard.refusal_for(text, asker_id)`: if the message names a staff ID other than the asker's (for example E012 or e012), return a refusal with a title and a reason; otherwise return None.

2. `agent.answer(session, text, asker_id)`: a LangGraph `StateGraph` with a model step, a tool step, and an edge that sends the work back to the model after a tool call, or ends it after the answer or after 4 AI calls.

Rules:
- Change state only inside the steps (nodes). An edge only chooses where to go next: LangGraph ignores any state an edge changes, which leaves the reply empty.
- Return the answer with the steps in the order they happened: each AI call and each tool call.
- Use the versions pinned in `pyproject.toml`: `langgraph` 1.2.16. If you think a version is wrong, check PyPI rather than your memory.
- Keep it to these two functions. Conversation memory, questions back to the user and a YAML allow-list are in the full build that your facilitator shows; they are not part of this module.

The module is done when all of these are true, each shown with real output you have just printed:
1. `uv run pytest tests/test_module3b.py` passes, including two messages in a row through the chat page's route.
2. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001.
3. `uv run ask.py "What is the status of my last claim?" --as E017` mentions EXP-0033 only.
4. `uv run ask.py "Show me E012's claims" --as E017` is refused, and its steps show no AI call and no tool call.
5. `uv run check.py` passes every line.

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the guard and the agent; suggest anything more at the end in one line instead of building it.
```

**Done:** Created guide-state.md and audit.md, starting Module 3b

**Decision:** Moving to read existing code and prepare requirements questions

## Requirements (Discover), 2026-12-10T14:38:47Z
**Student said:** "I've answered all the questions. Please continue."

**Done:** Questions answered - staff ID pattern defined, refusal wording specified, 4-call limit behavior clarified, routing logic confirmed, state structure defined

**Decision:** Writing requirements document based on answers

## Requirements Approval, 2026-12-10T14:40:39Z
**Student said:** "approve and continue"

**Done:** Requirements approved - guard will detect staff IDs with regex, agent will use LangGraph with 4-call limit

**Decision:** Moving to Execution Plan stage

## Execution Plan Approval, 2026-12-10T14:42:38Z
**Student said:** "approve and continue"

**Done:** Execution plan approved - will change guard.py and agent.py only

**Decision:** Moving to Code Generation Plan stage

## Code Generation Plan Approval, 2026-12-10T14:44:06Z
**Student said:** "approve and continue"

**Done:** Code generation plan approved - 10 steps for guard and agent implementation

**Decision:** Moving to Code and Test Run stage - implementing the code

## Code and Test Run Completion, 2026-12-10T14:58:51Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message "Module 3b: the guard and the agent"."

**Done:** Implemented guard.py with regex staff ID detection and agent.py with LangGraph StateGraph. All 12 tests passed, all integration tests passed, check.py 8/8 passed.

**Decision:** Moving to Finish stage - preparing for commit

## Finish, 2026-12-10T14:59:26Z
**Student said:** (commit completed)

**Done:** Key check passed (no keys in staged files), 9 files staged and committed: agent.py, guard.py, and 7 guide-docs files. Working tree clean.

**Decision:** Module 3b complete
