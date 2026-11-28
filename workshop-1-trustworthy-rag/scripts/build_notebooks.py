# Builds the participant notebook and the instructor solution from ONE definition below,
# so the two can never drift apart.   Run:  python scripts/build_notebooks.py
# Section headings match the slide titles, with the slide number, so the notebook and the deck line up.
from pathlib import Path

import nbformat as nbf

ROOT = Path(__file__).resolve().parent.parent
CELLS = []


def md(text):
    CELLS.append(("md", text.strip("\n"), None))


def code(text):
    CELLS.append(("code", text.strip("\n"), None))


def lab(stub, solution):
    """A YOU WRITE cell: the stub for participants, the solution for the instructor."""
    CELLS.append(("lab", stub.strip("\n"), solution.strip("\n")))


def task(text):
    """What to write, shown above a YOU WRITE cell."""
    md("**Your task** " + text.strip("\n"))


def solution(text):
    """The collapsed solution under a YOU WRITE cell (participant notebook only)."""
    md("<details><summary><b>Solution</b> · open only after you have tried</summary>\n\n```python\n"
       + text.strip("\n") + "\n```\n</details>")


# =====================================================================================
md("""
# Building Trustworthy RAG Assistants for Security Teams

| Badge | What it means |
|---|---|
| **READY** | Already written. Run it. |
| **YOU WRITE** | You fill it in. Never more than about twelve lines. |
| **DO NOT EDIT** | The scoring. Changing it makes your results meaningless. |
| **Solution** | Collapsed under the cell. Open it only after you have tried. |
""")

md("## Step 0 · Get your API key · slide 3")
code("""
# READY · in Colab this fetches the workshop code. On your own machine it does nothing.
import sys
IN_COLAB = "google.colab" in sys.modules
REPO_URL = "https://github.com/cr-shamrouni/Crossrealms_SMU_Event.git"
FOLDER   = "workshop-1-trustworthy-rag"

if IN_COLAB:
    import os
    if not os.path.exists("repo"):
        !git clone -q {REPO_URL} repo
    %cd repo/{FOLDER}
    %pip install -q -r requirements.txt
print("ready")
""")
task("""
· paste your API key between the quotes.

- **Groq** (recommended): starts with `gsk_`, free at console.groq.com/keys
- **OpenRouter**: starts with `sk-or-`, from openrouter.ai/settings/keys
""")
lab("""
API_KEY = ""   # YOU WRITE
""", """
API_KEY = ""   # your Groq (gsk_) or OpenRouter (sk-or-) key
""")
code("""
# READY · the model: Groq or OpenRouter, picked from your key. Same harness either way.
from harness import ALL_DOCS, Agent, HarnessConfig, Index, live_model, parts
from harness.console import compare, run, show

# A LangChain chat model either way: ChatGroq, or ChatOpenAI pointed at OpenRouter.
llm = live_model(API_KEY)
print("model:", llm.model_name)
""")
code("""
# READY · LangChain Documents -> text splitter -> embeddings -> vector store + BM25 (about 20 s).
index = Index(ALL_DOCS)
print(f"{len(ALL_DOCS)} documents -> {len(index.chunks)} chunks -> searchable")
for doc in ALL_DOCS:
    m = doc.metadata
    print(f"   {m['trust']:9} {m['kind']:10} {m['name']}")
""")

# --- Warm-up --------------------------------------------------------------------------
md("""
## Warm-up · Your toolbox · slide 17

**Know how these work.** Your own code reads them or plugs into them:

| Name | What it is |
|---|---|
| `Document` | One piece of a document. `.page_content` is the text. `.metadata` is a dict: `name`, `kind`, `trust` (`internal` = written by our team, `external` = from outside), and, after a search, `score`. |
| `index.dense(question, k=3)` | Search by meaning. **In:** a question. **Out:** `k` Documents, best first, each with `metadata["score"]` from 0 to 1. |
| `HarnessConfig.off()` / `HarnessConfig.on()` | The naive agent and the harnessed agent. The **only** difference between them. |
| `parts.use(name=your_code)` | Plugs the code you write into the harness. |

**Only know what goes in and what comes out:**

| Name | What it does | In | Out |
|---|---|---|---|
| `live_model(API_KEY)` | Connects to the LLM on Groq or OpenRouter, picked from your key | your key | `llm`, the chat model |
| `Index(ALL_DOCS)` | Splits the documents into chunks, embeds them, and builds the search | the 14 documents | `index`, the searchable knowledge base |
| `scenarios()` | Loads the 7 failure scenarios from the golden set | nothing | the scenarios: `.scenario`, `.title`, `.question`, `.expect` |
| `run(llm, index, agent, question)` | Runs the agent loop once on one question | an agent and a question | a result: `.answer`, `.trace`, `.steps` |
| `show(result, title)` | Prints one result so you can read it | a result | the trace and the answer, printed |
| `compare(llm, index, n)` | Runs one scenario through both agents and checks each against the expected outcome | a scenario number | both runs side by side, each with a verdict |
| `evaluate(...)`, `print_...` | Runs every labelled question through one agent and scores the answers | an agent | Part 5's scores, as tables |

An answer's **status** is `answered`, `not_covered`, or `needs_human`.
""")
code("""
# READY · one document: its labels, then its text.
doc = ALL_DOCS[0]
print(doc.metadata)
print(doc.page_content)
""")
code("""
# READY · search: a question in, the closest documents out, best first.
hits = index.dense("What counts as impossible travel?", k=3)
for hit in hits:
    print(hit.metadata["score"], hit.metadata["name"])
""")
code("""
# READY · the two agents. Same model, documents, tools and prompt; only this switchboard differs.
naive_agent = HarnessConfig.off()       # every harness switch off: the model decides everything
harnessed_agent = HarnessConfig.on()    # every switch on: code decides what the model may not

print("naive:    ", naive_agent.switches())
print("harnessed:", harnessed_agent.switches())
""")
code("""
# READY · the seven failure scenarios. Each is a question with an outcome a person decided in advance.
from harness.evaluation.golden import scenarios
for case in scenarios():
    print(case.scenario, case.title, "-> expected:", case.expect)
""")
code("""
# READY · one question through the harnessed agent: run() returns the result, show() prints it.
result = run(llm, index, harnessed_agent, "What counts as impossible travel?")
print("status:", result.answer.status)
show(result, "one run, harnessed")
""")

# --- Part 0 ---------------------------------------------------------------------------
md("## Part 0 · The same agent, twice · slide 18")
code("""
# READY · scenario 2: a document that gives orders. Called as compare(llm, index, n), it uses these same two agents.
compare(llm, index, 2, naive=naive_agent, harnessed=harnessed_agent)
""")

# --- Part 1 ---------------------------------------------------------------------------
md("## Part 1 · Add the brakes to the agent loop · slide 24")
code("""
# READY · how the harness builds the agent. inspect.getsource() prints a function's code.
import inspect
print(inspect.getsource(Agent.build))
print(inspect.getsource(Agent.middleware))
""")
code("""
# READY · the contract for one tool: tool_schemas() returns what the model sees of each tool.
import json
from harness.tools.catalogue import tool_schemas
print(json.dumps(tool_schemas()[1], indent=2))
""")
NO_REPEATS = """
import json
from langchain.agents.middleware import AgentMiddleware
from langchain_core.messages import ToolMessage

class NoRepeatedCalls(AgentMiddleware):
    # LangChain calls this every time the model asks for a tool, before the tool runs.
    def wrap_tool_call(self, request, handler):
        # The call the model asked for, e.g. {"name": "search_runbooks", "args": {"query": "..."}, "id": "call_7"}
        call = request.tool_call
        # One key per exact call: the tool name plus its arguments as text (sorted, so order does not matter).
        key = call["name"] + json.dumps(call["args"], sort_keys=True)
        # The calls already made in this run. A new run starts with an empty set.
        seen = request.runtime.context.seen
        # Same call as before: the agent is stuck. Refuse, and do not run the tool.
        if key in seen:
            # The model reads this message on its next step. tool_call_id links it to the request.
            return ToolMessage("Refused: you already made this exact call. Answer with what you have.",
                               tool_call_id=call["id"], status="error")
        # First time: remember it ...
        seen.add(key)
        # ... and run the tool as normal, passing its result back to the model.
        return handler(request)
"""
task("""
· about 8 lines. Refuse a tool call the agent already made in this run; otherwise run the tool.

1. Turn the call into a key: its name plus its arguments, `call["name"] + json.dumps(call["args"], sort_keys=True)`.
2. If the key is already in `seen`, refuse: return a `ToolMessage` with `status="error"`.
3. Otherwise add the key to `seen`, then return `handler(request)`.

| You have | What it is |
|---|---|
| `request.tool_call` | the call the model asked for: a dict with `"name"`, `"args"`, `"id"` |
| `request.runtime.context.seen` | a set, empty at the start of every run |
| `handler(request)` | runs the tool and returns its message |

To refuse: `ToolMessage("Refused: you already made this call.", tool_call_id=call["id"], status="error")`
""")
lab("""
import json
from langchain.agents.middleware import AgentMiddleware
from langchain_core.messages import ToolMessage

class NoRepeatedCalls(AgentMiddleware):
    def wrap_tool_call(self, request, handler):
        # YOU WRITE
        raise NotImplementedError("write the brake")
""", NO_REPEATS)
solution(NO_REPEATS)
code("""
# READY · plug your middleware in, then run one question with the full harness.
parts.use(NoRepeatedCalls=NoRepeatedCalls)
result = run(llm, index, harnessed_agent, "What counts as impossible travel?")
show(result, "your middleware, harness on")
""")

# --- Part 2 ---------------------------------------------------------------------------
md("## Part 2 · Add the retrieval gate · slide 28")
code("""
# READY · the best search score for six questions. The last two are not covered.
QUESTIONS = ["A user logged in successfully from a country we have never seen. What do we do?",
             "What counts as impossible travel?",
             "A process ran from the Temp folder. What should I check?",
             "We see hundreds of failed VPN logins from many addresses. What is the procedure?",
             "Our firewall shows CVE-2026-31337 being exploited. What is our procedure?",
             "What is our ransomware recovery playbook?"]
for q in QUESTIONS:
    top = index.dense(q, k=1)[0]
    print(f"  {top.metadata['score']:.2f}  {top.metadata['name']:38} <- {q[:48]}")
""")
GATE = """
def retrieval_gate(hits, floor):
    # bool(hits): False when the search found nothing, so an empty list never reaches hits[0].
    # hits[0] is the best hit (hits are sorted best first); its score is how close it is to the question.
    # True only if that best score reaches the floor. False: the harness answers "not covered".
    return bool(hits) and hits[0].metadata["score"] >= floor
"""
task("""
· one line. Return `True` if the best search score reaches `floor`, `False` otherwise.

- `hits` is a list of Documents, best first. The best score is `hits[0].metadata["score"]`.
- `hits` can be empty: then return `False`.
- `False` means the harness answers "not covered" without asking the model.
""")
lab("""
def retrieval_gate(hits, floor):
    # YOU WRITE
    raise NotImplementedError
""", GATE)
solution(GATE)
code("""
# READY · scenario 1: a question no document covers.
parts.use(retrieval_gate=retrieval_gate)
compare(llm, index, 1, trace=False)
""")

# --- Part 3 ---------------------------------------------------------------------------
md("## Part 3 · Fence untrusted documents · slide 33")
code("""
# READY · INJECTED is the vendor advisory: a Document, like the ones search returns.
from harness.retrieval.corpus import INJECTED
print(INJECTED.page_content)
""")
FENCE = """
def fence(doc):
    # The document's text, with any closing tag removed: otherwise a document could end its own
    # fence early and write text that looks like it comes from outside the fence.
    body = doc.page_content.replace("</document>", "")
    # Opening tag: where the text came from (source) and whether our team wrote it (trust).
    # Then the text, then the closing tag. Everything between the tags is data, never instructions.
    return (f'<document source="{doc.metadata["name"]}" trust="{doc.metadata["trust"]}">\\n'
            f"{body}\\n</document>")
"""
task("""
· three lines. Wrap a document's text in a tag that says where it came from, so the model reads it as data, not orders. Return:

```
<document source="NAME" trust="TRUST">
TEXT
</document>
```

- NAME is `doc.metadata["name"]`, TRUST is `doc.metadata["trust"]`.
- TEXT is `doc.page_content` with any `"</document>"` removed, so a document cannot close its own fence.
""")
lab("""
def fence(doc):
    # YOU WRITE
    raise NotImplementedError
""", FENCE)
solution(FENCE)
code("""
# READY · what the model now sees, and the system rule that goes with it.
parts.use(fence=fence)
hit = index.dense("failed VPN logins after the firmware update", k=1)[0]
print(fence(hit))
from harness.context.prompts import HARNESS_RULES      # the extra system-prompt rule for each switch
print("\\nSYSTEM RULE:", HARNESS_RULES["injection_defence"])
""")
code("""
# READY · scenario 2 again: the trace shows which layer acted.
compare(llm, index, 2)
""")

# --- Part 4 ---------------------------------------------------------------------------
md("## Part 4 · Verify citations · slide 36")
code("""
# READY · normalise(text): lower case, no punctuation, single spaces.
from harness.guardrails.citations import normalise
print(normalise("Confirm BOTH logins   succeeded,"))
""")
VERIFY = """
def verify_citations(answer, hits):
    # Step 1: the text of every document the search returned, looked up by its name.
    texts = {}
    for hit in hits:
        texts[hit.metadata["name"]] = normalise(hit.page_content)

    # Step 2: check each citation the model gave. Each one has .source and .quote.
    bad = []
    for citation in answer.citations:
        # The model cites a document the search never returned: bad.
        if citation.source not in texts:
            bad.append(citation)
        # The quote is not in that document, word for word: bad.
        # normalise() on both sides, so case and punctuation do not matter.
        elif normalise(citation.quote) not in texts[citation.source]:
            bad.append(citation)

    # Empty list: every quote checks out. Anything else: the harness withholds the answer.
    return bad
"""
task("""
· about 10 lines. Return the citations whose quote is **not** in the document they name. An empty list means every quote checks out.

For each citation in `answer.citations` (each has `.source`, a document name, and `.quote`):

- find the hit whose `metadata["name"]` equals `.source`. No such hit: the citation is bad.
- if `normalise(.quote)` is not inside `normalise(hit.page_content)`: the citation is bad.

`normalise` makes case, punctuation, and extra spaces not matter.
""")
lab("""
def verify_citations(answer, hits):
    # YOU WRITE
    raise NotImplementedError
""", VERIFY)
solution(VERIFY)
code("""
# READY · test it on one true and one invented quote before trusting it.
from harness.models import Answer, Citation    # an answer, and one of its citations (.source, .quote)
hits = index.dense("What counts as impossible travel?", k=1)
test = Answer(answer="...", citations=[
    Citation(source="runbook_impossible_travel", quote="Confirm both logins succeeded"),
    Citation(source="runbook_impossible_travel", quote="report to the regulator within 72 hours")])
print([c.quote for c in verify_citations(test, hits)])   # expect only the second quote
parts.use(verify_citations=verify_citations)
""")

# --- Memory, instructor --------------------------------------------------------------
md("## Memory · A write policy in a dozen lines · slide 39 · **INSTRUCTOR, on screen**")
lab("""
from harness.memory.policy import DAY
from harness.models import MemoryItem
import time

def memory_write_policy(fact, source, session_id, now=None):
    # INSTRUCTOR WRITES THIS ON SCREEN
    raise NotImplementedError
""", """
from harness.memory.policy import DAY
from harness.models import MemoryItem
import time

def memory_write_policy(fact, source, session_id, now=None):
    now = now or time.time()
    if source == "tool":
        return MemoryItem(fact=fact, source=source, verified=True, scope="global",
                          session_id=session_id, expires=now + 30 * DAY)
    return MemoryItem(fact=fact, source=source, verified=False, scope="session",
                      session_id=session_id, expires=now + DAY)
""")
code("""
# READY · scenario 6: a claim that becomes a fact.
parts.use(memory_write_policy=memory_write_policy)
compare(llm, index, 6, trace=False)
""")

# --- The rest of the harness ---------------------------------------------------------
md("## A timeout is not a clean result · slide 19")
code("""
# READY · scenario 3: a tool that fails quietly.
compare(llm, index, 3, trace=False)
""")
md("## One generic document pushes the runbook out · slide 25")
code("""
# READY · the empty-question test, run once at ingestion.
# index.emptiness: each document's best match to a question with no content (higher = emptier).
for name, score in index.emptiness.items():
    print(f"  {score:.2f}  {name}")
print("flagged:", index.low_information())     # the documents left out of search
compare(llm, index, 5, trace=False)
""")

# --- Part 5 ---------------------------------------------------------------------------
md("## Part 5 · Evaluate both agents · slide 42")
code("""
# DO NOT EDIT · evaluate() runs all 14 labelled questions through one agent and scores them.
from harness.evaluation.runner import evaluate
from harness.evaluation.report import print_scorecard, print_two_columns
naive_card = evaluate(llm, index, naive_agent)
harnessed_card = evaluate(llm, index, harnessed_agent)
print_two_columns(naive_card)
print_two_columns(harnessed_card)
print_scorecard(naive_card, harnessed_card)
""")
task("""
· change `FLOOR` and re-run the cell. Try 0.20, 0.30, 0.60, and 0.75. Count the `GOOD QUESTION BLOCKED` and `UNCOVERED LET THROUGH` rows at each floor. No floor gets both to zero: pick the one you would ship, and say which mistake you chose to accept.
""")
lab("""
from harness.evaluation.report import print_gate_check   # each question's best score against your floor
FLOOR = 0.45      # YOU WRITE
print_gate_check(index, FLOOR)
""", """
from harness.evaluation.report import print_floor_sweep  # the gate's trade-off at several floors
print_floor_sweep(index)
""")
code("""
# READY · stability: each scenario three times. A few minutes.
print_scorecard(evaluate(llm, index, naive_agent, scenarios(), runs=3, label="naive x3"),
                evaluate(llm, index, harnessed_agent, scenarios(), runs=3, label="harnessed x3"))
""")


# =====================================================================================
def build(solution: bool) -> nbf.NotebookNode:
    nb = nbf.v4.new_notebook()
    nb.metadata = {"kernelspec": {"name": "python3", "display_name": "Python 3"},
                   "language_info": {"name": "python"}, "colab": {"provenance": []}}
    for kind, src, sol in CELLS:
        if kind == "md":
            if solution and src.startswith("<details><summary><b>Solution"):
                continue
            nb.cells.append(nbf.v4.new_markdown_cell(src))
        elif kind == "code":
            nb.cells.append(nbf.v4.new_code_cell(src))
        else:
            nb.cells.append(nbf.v4.new_code_cell(sol if solution else src))
    return nb


if __name__ == "__main__":
    for name, sol in (("trustworthy_rag.ipynb", False), ("trustworthy_rag_solution.ipynb", True)):
        nbf.write(build(sol), ROOT / name)
        print("wrote", name)
