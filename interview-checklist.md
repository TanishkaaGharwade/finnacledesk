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

1. FinnacleDesk has four layers: the chat page (UI), the server (`main.py`), the handler (`handler.py`), and the Gemini client (`gemini_client.py` - what I built in Module 1). Each layer has one job: UI collects questions, server routes them, handler orchestrates the flow, and my client talks to Google's API with retry logic. In Module 3b, I added an agent layer using LangGraph with a model step, a tool step, and a routing edge—when Karan asks "What is the status of my last claim?", the steps show ["ai", "tool", "ai"], meaning the model decided to call get_my_expense_claims, the tool returned EXP-0033, and the model answered from that data.

2. Skip it. The split_into_rules() function only processes sections that match RULE_ID_PATTERN (### [A-Z]+-\d{3} Title). Any text without a valid rule heading is ignored.

3. mod3a: The `get_my_expense_claims` tool in `finnacle_mcp_server/server.py` has zero input parameters (enforced by an empty Pydantic model `GetMyExpenseClaimsInput`), so the AI model cannot specify which employee's data to fetch. Instead, the tool reads the employee ID from `ctx.request_context.meta.asker_id` using `getattr()`, which the desk's runtime sets outside the model's control—this means even a compromised or manipulated prompt cannot access another employee's expense claims. mod3b: The guard in `guard.py` uses regex pattern `\b[Ee]\d{3,4}\b` to detect staff IDs in the message text and refuses before any AI call—when E017 asks "Show me e012's claims", the response has only one step with kind "refusal" and title "Only your own claims", proving the model never saw the question.

4. When Gemini's API fails, my implementation in `gemini_client.py` retries automatically up to 3 attempts total, waiting 1 second then 2 seconds between tries using tenacity's exponential backoff. If all attempts fail, the employee sees a friendly message: "I'm having trouble connecting right now." This handles transient overload without crashing the desk.

5. In Module 1, only the employee's question text and a system instruction go to Gemini - no sensitive data yet. The API key stays in `.env` and is read via `os.getenv("GEMINI_API_KEY")` - I verified with the key check command `git grep --cached -lE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` that found nothing in staged files. The key is never printed, logged, or written anywhere in the code.

6.Return an empty list when the search finds nothing. If the index hasn't been built, the given open_collection() raises a clear FileNotFoundError asking to run build_index.py, and search() doesn't catch that error, so we see it immediately.

7. My test call "What is FinnacleDesk?" took 2.77 seconds and used 82 tokens total (44 input + 38 output). These real counts come from `response.usage_metadata` and go to LangSmith via the `@traceable` decorator for cost tracking. The function measures total duration including any retry waits, so the employee knows the actual response time.

8. mod1 - The call_gemini() function was constructed following the G.U.I.D.E. learning method. Further information on my project brief, methods and coding can be located in guide-docs/. Moreover, within gemini_client.py I produced a decorated function for re-trying and fundamental features. Total around 60 lines of code were generated. This is signified by the associated commit label of “module-1”. Testing was effective and returned results of ‘6 passed, 1 skipped’ and ‘7/7 checks passed’ from pytest and check.py respectively.

mod2 - Best first, in the order Chroma returns them. Chroma already sorts by distance (closest first), so we keep that order when building the passages list.
