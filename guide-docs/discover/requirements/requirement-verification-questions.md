# Requirements Verification Questions - Module 3b

## Assumptions

Before asking questions, here are the assumptions I'm making based on the code and tests:

1. **Staff ID format**: Staff IDs follow the pattern E### (letter E followed by 3 digits), case-insensitive
2. **Guard logic**: The guard should detect ANY staff ID in the message text, not just at specific positions
3. **LangGraph state**: The state dict will track conversation contents, steps list, token counts, and tool results
4. **Tool results format**: Each tool result needs both the name and the data returned
5. **Stop conditions**: The agent stops when either (a) the model gives a text answer with no tool requests, or (b) 4 AI calls have been made

## Questions

### Question 1: Staff ID detection scope
When the guard searches for staff IDs, should it:

A. Match only complete words (e.g., "E012" but not "E0123" or "XE012")  
B. Match the pattern anywhere in text even if part of a larger string  
C. Use word boundaries but allow punctuation (e.g., "(E012)" or "E012's")  
D. Other (please describe)

**Recommended: C** - Word boundaries with punctuation makes sense for natural language while avoiding false positives from codes like "E0123ABC".

[Answer]: D - The letter E, in capitals or not, followed by three or four digits, as a whole word. This matches the actual staff ID format (E012, E017, etc.) and avoids refusing harmless messages. C

---

### Question 2: When the agent hits the 4-call limit
If the agent stops because it reached 4 AI calls and the model still wants more tools, should:

A. Return an empty reply ("") and let the usage show the user what happened  
B. Return a default message like "I need more information. Please contact Finance."  
C. Return whatever partial text the model provided in earlier turns  
D. Other (please describe)

**Recommended: A** - The tests expect `reply: ""` when stopped at the limit, and the handler will convert that to FINANCE_TEAM_REPLY.

[Answer]: A - Stop, even if there is no reply yet. The given handler.py turns an empty reply into 'Please contact the Finance team'. A

---

### Question 3: Refusal message wording
When the guard refuses a message asking about another employee's claims, the reason should:

A. Be generic: "You can only view your own information"  
B. Be specific: "You cannot view E012's expense claims"  
C. Explain the rule: "For privacy, you can only access your own claims and Finance policies"  
D. Other (please describe)

**Recommended: C** - Educational and clear for employees learning the system.

[Answer]: D - Title "Only your own claims", reason "You can only see your own expense claims. Other employees' claims are private." Don't repeat the other person's ID.C

---

### Question 4: LangGraph routing after tool execution
After the tool step runs, the routing edge should:

A. Always go back to the model step (the model will decide if it's done)  
B. Check if we have enough information and end if the tool returned results  
C. Go back to model only if fewer than MAX_AI_CALLS, otherwise end  
D. Other (please describe)

**Recommended: A** - The model decides when it has enough information to answer; we just enforce the call limit at the model step.

[Answer]: A - Always go back to the model step. The model step counts the AI calls in the state. The edge runs right after the model step and only reads that count: go to the tool step if the model asked for tools and fewer than 4 calls have been made, otherwise end. After the tool step, always go back to the model. A

---

### Question 5: Handling tool call failures
If a tool call raises an exception (e.g., MCP server error), should the agent:

A. Pass the error to Gemini as a tool result and let it try to answer or request another tool  
B. Stop immediately and return an empty reply  
C. Catch the error in the tool step and return a user-friendly message  
D. Other (please describe)

**Recommended: A** - The tests show tool errors are passed to the model in tool_reply(); Gemini can handle failures gracefully.

[Answer]: A - Tell the model. The given tool_reply() and tool_step() already handle a failed tool.A

---

### Question 6: State structure naming
For the LangGraph state TypedDict, should the key names be:

A. Match the return dict exactly: `reply`, `steps`, `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, `tool_results`  
B. Use shorter names during processing and map them at return time  
C. Include the conversation `contents` list and derive the return dict from state  
D. Other (please describe)

**Recommended: C** - Keep `contents` (the conversation), `steps`, `ai_calls`, token counts, and `tool_results` in state; derive `reply` from the final model response.

[Answer]: D - The conversation, the counters, the steps, the tool results and the reply. Everything answer() must return is built up step by step, so nothing is lost or out of order. The state includes: contents (the conversation list), steps (the list of what happened), ai_calls, input_tokens, output_tokens, total_tokens, tool_results, and reply (extracted from the final model text).

---
