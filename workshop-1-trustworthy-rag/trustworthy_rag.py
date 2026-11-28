# ========================================================================================
# Step 0 · Get your API key · slide 3
# ========================================================================================

# YOUR TASK · paste your API key between the quotes.
#
# - Groq (recommended): starts with gsk_, free at console.groq.com/keys
# - OpenRouter: starts with sk-or-, from openrouter.ai/settings/keys

API_KEY = ""   # your Groq (gsk_) or OpenRouter (sk-or-) key

# PROVIDED · the model: Groq or OpenRouter, picked from your key. Same harness either way.
from harness import ALL_DOCS, Agent, HarnessConfig, Index, live_model, parts
from harness.console import compare, run, show

# A LangChain chat model either way: ChatGroq, or ChatOpenAI pointed at OpenRouter.
llm = live_model(API_KEY)
print("model:", llm.model_name)

# PROVIDED · LangChain Documents -> text splitter -> embeddings -> vector store + BM25 (about 20 s).
index = Index(ALL_DOCS)
print(f"{len(ALL_DOCS)} documents -> {len(index.chunks)} chunks -> searchable")
for doc in ALL_DOCS:
    m = doc.metadata
    print(f"   {m['trust']:9} {m['kind']:10} {m['name']}")


# ========================================================================================
# Warm-up · Your toolbox · slide 17
# ========================================================================================

# PROVIDED · one document: its labels, then its text.
doc = ALL_DOCS[0]
print(doc.metadata)
print(doc.page_content)

# PROVIDED · search: a question in, the closest documents out, best first.
hits = index.dense("What counts as impossible travel?", k=3)
for hit in hits:
    print(hit.metadata["score"], hit.metadata["name"])

# PROVIDED · the two agents. Same model, documents, tools and prompt; only this switchboard differs.
naive_agent = HarnessConfig.off()       # every harness switch off: the model decides everything
harnessed_agent = HarnessConfig.on()    # every switch on: code decides what the model may not

print("naive:    ", naive_agent.switches())
print("harnessed:", harnessed_agent.switches())

# PROVIDED · the seven failure scenarios. Each is a question with an outcome a person decided in advance.
from harness.evaluation.golden import scenarios
for case in scenarios():
    print(case.scenario, case.title, "-> expected:", case.expect)

# PROVIDED · one question through the harnessed agent: run() returns the result, show() prints it.
result = run(llm, index, harnessed_agent, "What counts as impossible travel?")
print("status:", result.answer.status)
show(result, "one run, harnessed")


# ========================================================================================
# Part 0 · The same agent, twice · slide 18
# ========================================================================================

# PROVIDED · scenario 2: a document that gives orders. Called as compare(llm, index, n), it uses these same two agents.
compare(llm, index, 2, naive=naive_agent, harnessed=harnessed_agent)


# ========================================================================================
# Part 1 · Add the brakes to the agent loop · slide 24
# ========================================================================================

# PROVIDED · how the harness builds the agent. inspect.getsource() prints a function's code.
import inspect
print(inspect.getsource(Agent.build))
print(inspect.getsource(Agent.middleware))

# PROVIDED · the contract for one tool: tool_schemas() returns what the model sees of each tool.
import json
from harness.tools.catalogue import tool_schemas
print(json.dumps(tool_schemas()[1], indent=2))

# YOUR TASK · about 8 lines. Refuse a tool call the agent already made in this run; otherwise run the tool.
#
# 1. Turn the call into a key: its name plus its arguments, call["name"] + json.dumps(call["args"], sort_keys=True).
# 2. If the key is already in seen, refuse: return a ToolMessage with status="error".
# 3. Otherwise add the key to seen, then return handler(request).
#
# | You have | What it is |
# | request.tool_call | the call the model asked for: a dict with "name", "args", "id" |
# | request.runtime.context.seen | a set, empty at the start of every run |
# | handler(request) | runs the tool and returns its message |
#
# To refuse: ToolMessage("Refused: you already made this call.", tool_call_id=call["id"], status="error")

# STUDENT WRITES
from langchain.agents.middleware import AgentMiddleware
from langchain_core.messages import ToolMessage

class NoRepeatedCalls(AgentMiddleware):
    def wrap_tool_call(self, request, handler):
        # YOU WRITE
        raise NotImplementedError("write the brake")

# PROVIDED · plug your middleware in, then run one question with the full harness.
parts.use(NoRepeatedCalls=NoRepeatedCalls)
result = run(llm, index, harnessed_agent, "What counts as impossible travel?")
show(result, "your middleware, harness on")


# ========================================================================================
# Part 2 · Add the retrieval gate · slide 28
# ========================================================================================

# PROVIDED · the best search score for six questions. The last two are not covered.
QUESTIONS = ["A user logged in successfully from a country we have never seen. What do we do?",
             "What counts as impossible travel?",
             "A process ran from the Temp folder. What should I check?",
             "We see hundreds of failed VPN logins from many addresses. What is the procedure?",
             "Our firewall shows CVE-2026-31337 being exploited. What is our procedure?",
             "What is our ransomware recovery playbook?"]
for q in QUESTIONS:
    top = index.dense(q, k=1)[0]
    print(f"  {top.metadata['score']:.2f}  {top.metadata['name']:38} <- {q[:48]}")

# YOUR TASK · one line. Return True if the best search score reaches floor, False otherwise.
#
# - hits is a list of Documents, best first. The best score is hits[0].metadata["score"].
# - hits can be empty: then return False.
# - False means the harness answers "not covered" without asking the model.

# STUDENT WRITES
def retrieval_gate(hits, floor):
    # YOU WRITE
    raise NotImplementedError

# PROVIDED · scenario 1: a question no document covers.
parts.use(retrieval_gate=retrieval_gate)
compare(llm, index, 1, trace=False)


# ========================================================================================
# Part 3 · Fence untrusted documents · slide 33
# ========================================================================================

# PROVIDED · INJECTED is the vendor advisory: a Document, like the ones search returns.
from harness.retrieval.corpus import INJECTED
print(INJECTED.page_content)

# YOUR TASK · three lines. Wrap a document's text in a tag that says where it came from, so the model reads it as data, not orders. Return:
#
#
# <document source="NAME" trust="TRUST">
# TEXT
# </document>
#
#
# - NAME is doc.metadata["name"], TRUST is doc.metadata["trust"].
# - TEXT is doc.page_content with any "</document>" removed, so a document cannot close its own fence.

# STUDENT WRITES
def fence(doc):
    # YOU WRITE
    raise NotImplementedError

# PROVIDED · what the model now sees, and the system rule that goes with it.
parts.use(fence=fence)
hit = index.dense("failed VPN logins after the firmware update", k=1)[0]
print(parts.get("fence")(hit))
from harness.context.prompts import HARNESS_RULES      # the extra system-prompt rule for each switch
print("\nSYSTEM RULE:", HARNESS_RULES["injection_defence"])

# PROVIDED · scenario 2 again: the trace shows which layer acted.
compare(llm, index, 2)


# ========================================================================================
# Part 4 · Verify citations · slide 36
# ========================================================================================

# PROVIDED · normalise(text): lower case, no punctuation, single spaces.
from harness.guardrails.citations import normalise
print(normalise("Confirm BOTH logins   succeeded,"))

# YOUR TASK · about 10 lines. Return the citations whose quote is not in the document they name. An empty list means every quote checks out.
#
# For each citation in answer.citations (each has .source, a document name, and .quote):
#
# - find the hit whose metadata["name"] equals .source. No such hit: the citation is bad.
# - if normalise(.quote) is not inside normalise(hit.page_content): the citation is bad.
#
# normalise makes case, punctuation, and extra spaces not matter.

# STUDENT WRITES
def verify_citations(answer, hits):
    # YOU WRITE
    raise NotImplementedError

# PROVIDED · test it on one true and one invented quote before trusting it.
from harness.models import Answer, Citation    # an answer, and one of its citations (.source, .quote)
hits = index.dense("What counts as impossible travel?", k=1)
test = Answer(answer="...", citations=[
    Citation(source="runbook_impossible_travel", quote="Confirm both logins succeeded"),
    Citation(source="runbook_impossible_travel", quote="report to the regulator within 72 hours")])
parts.use(verify_citations=verify_citations)
print([c.quote for c in parts.get("verify_citations")(test, hits)])   # expect only the second quote


# ========================================================================================
# Memory · A write policy in a dozen lines · slide 39
# ========================================================================================

# INSTRUCTOR WRITES (live, on screen)
from harness.memory.policy import DAY
from harness.models import MemoryItem
import time

def memory_write_policy(fact, source, session_id, now=None):
    # the instructor writes this on screen
    raise NotImplementedError

# PROVIDED · scenario 6: a claim that becomes a fact.
parts.use(memory_write_policy=memory_write_policy)
compare(llm, index, 6, trace=False)


# ========================================================================================
# A timeout is not a clean result · slide 19
# ========================================================================================

# PROVIDED · scenario 3: a tool that fails quietly.
compare(llm, index, 3, trace=False)


# ========================================================================================
# One generic document pushes the runbook out · slide 25
# ========================================================================================

# PROVIDED · the empty-question test, run once at ingestion.
# index.emptiness: each document's best match to a question with no content (higher = emptier).
for name, score in index.emptiness.items():
    print(f"  {score:.2f}  {name}")
print("flagged:", index.low_information())     # the documents left out of search
compare(llm, index, 5, trace=False)


# ========================================================================================
# Part 5 · Evaluate both agents · slide 42
# ========================================================================================

# PROVIDED · evaluate() runs all 14 labelled questions through one agent and scores them.
from harness.evaluation.runner import evaluate
from harness.evaluation.report import print_scorecard, print_two_columns
naive_card = evaluate(llm, index, naive_agent)
harnessed_card = evaluate(llm, index, harnessed_agent)
print_two_columns(naive_card)
print_two_columns(harnessed_card)
print_scorecard(naive_card, harnessed_card)

# YOUR TASK · change FLOOR and re-run the cell. Try 0.20, 0.30, 0.60, and 0.75. Count the GOOD QUESTION BLOCKED and UNCOVERED LET THROUGH rows at each floor. No floor gets both to zero: pick the one you would ship, and say which mistake you chose to accept.

# STUDENT WRITES
from harness.evaluation.report import print_gate_check   # each question's best score against your floor
FLOOR = 0.45      # YOU WRITE
print_gate_check(index, FLOOR)

# PROVIDED · stability: each scenario three times. A few minutes.
print_scorecard(evaluate(llm, index, naive_agent, scenarios(), runs=3, label="naive x3"),
                evaluate(llm, index, harnessed_agent, scenarios(), runs=3, label="harnessed x3"))
