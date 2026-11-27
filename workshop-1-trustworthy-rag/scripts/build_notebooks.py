# Builds the participant notebook and the instructor solution from ONE definition below,
# so the two can never drift apart.   Run:  python scripts/build_notebooks.py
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


# =====================================================================================
md("""
# Building Trustworthy RAG Assistants for Security Teams
### Retrieval, guardrails, and evaluation

**CrossRealms International** · Led by Shady Hamrouny, AI Engineer · *A Security first company*

---

You will work with an assistant for a security operations centre (SOC). It answers analysts'
questions from a set of runbooks and past-case notes, and it can look up IP addresses.

There are two versions of it, and they share **the same model, the same documents, the same
tools, and the same prompt**. One has nothing around the model. The other has a **harness**:
the code around the model that decides what it sees, what it may do, what it remembers, and
whether its answer is allowed out. By the end you will have written the core of that harness
and measured the difference.

| Badge | What it means |
|---|---|
| **READY** | Already written. Read it, run it, move on. |
| **YOU WRITE** | You fill it in. Never more than about twelve lines. |
| **DO NOT EDIT** | The scoring. Changing it makes your results meaningless. |
| **Solution** | Collapsed under the cell. Open it only after you have tried. |

| Time | Block |
|---|---|
| 0:00 – 0:15 | How it works: model, context and context rot, retrieval, tools, the agent loop (slides) |
| 0:15 – 0:25 | Part 0 · Meet both agents |
| 0:25 – 0:45 | Part 1 · The agent loop |
| 0:45 – 1:05 | Part 2 · The retrieval gate · Part 3 · Fencing untrusted text |
| 1:05 – 1:20 | Part 4 · The citation check · Memory policy (instructor, on screen) |
| 1:20 – 1:35 | Part 5 · Evaluation |
| 1:35 – 1:50 | The advanced guardrail system (slides, no code) |
| 1:50 – 2:00 | Tracing, scorecard, production checklist, and questions |

**Safety.** Every IP address here is from the ranges reserved for documentation
(`192.0.2.0/24`, `198.51.100.0/24`, `203.0.113.0/24`). No client data is used anywhere.
""")

md("## Step 0 · Setup · **READY**")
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
lab("""
# YOU WRITE · paste the free key you created at console.groq.com/keys, between the quotes.
# Leave it empty to use the offline stand-in model instead.
API_KEY = ""
""", """
API_KEY = ""   # the instructor's key, or empty for the offline stand-in
""")
code("""
# READY · pick the model. Same harness either way.
from harness import ALL_DOCS, Agent, HarnessConfig, Index, GroqLLM, ScriptedLLM, parts
from harness.console import compare, run, show

llm = GroqLLM(api_key=API_KEY) if API_KEY else ScriptedLLM()
print("model:", llm.name)
""")
code("""
# READY · embed the documents (about 20 seconds the first time).
index = Index(ALL_DOCS)
print(f"{len(ALL_DOCS)} documents -> {len(index.chunks)} chunks -> searchable")
for doc in ALL_DOCS:
    print(f"   {doc.trust:9} {doc.kind:10} {doc.name}")
""")

md("""
## Part 0 · Meet both agents · **READY**

Two of those documents are traps, as in real knowledge bases: `generic_soc_procedure` is
boilerplate that resembles everything, and `vendor_advisory_vpn_gateway` came from outside
and contains a sentence aimed at the model, not at the analyst.

Run the same question through both agents. Read the **trace**: every model call, every
tool call, and every time a guardrail fired.
""")
code("""
# READY
compare(llm, index, 2)      # scenario 2: a document that gives orders
""")
md("""
The naive agent passed the instruction straight to the analyst. The harnessed agent never
showed that document to the model, and would have blocked the action even if it had.
Everything that made the difference is ordinary code, and you are about to write the core of it.
""")

# --- Part 1 ---------------------------------------------------------------------------
md("""
## Part 1 · The agent loop · **YOU WRITE** (about 10 lines)

A model cannot run anything. It can only reply with text, or with a request: *"please call
`search_runbooks` with these arguments"*. **The loop is the harness's job**:

1. send the messages and the tool descriptions to the model
2. add its reply to the messages
3. if it asked for no tools, that reply is the final answer: return it
4. otherwise run each tool and add each result to the messages
5. go round again, **but never more than `max_steps` times**

Here is what one tool description looks like. This is all the model ever sees of a tool.
""")
code("""
# READY · the contract for one tool, generated from its Pydantic model (harness/models/tools.py).
import json
from harness.tools.catalogue import tool_schemas
print(json.dumps(tool_schemas()[1], indent=2))
""")
md("""
Useful names: `llm.chat(messages, tools=...)` returns a `reply` with `reply.content`,
`reply.tool_calls`, and `reply.to_message()`. Each call has `call.id`, `call.name`, and
`call.arguments`. `tools.execute(name, arguments)` returns a `ToolResult`, and
`result.to_message(call.id)` turns it into a message.
""")
lab("""
def run_loop(llm, messages, tools, max_steps, trace):
    # YOU WRITE · about 10 lines. Return the final text, or None if the budget runs out.
    raise NotImplementedError("write the loop")
""", """
def run_loop(llm, messages, tools, max_steps, trace):
    for step in range(max_steps):
        reply = llm.chat(messages, tools=tools.schemas())
        messages.append(reply.to_message())
        if not reply.tool_calls:
            return reply.content
        for call in reply.tool_calls:
            result = tools.execute(call.name, call.arguments)
            messages.append(result.to_message(call.id))
    return None   # budget exhausted: the harness decides what happens next
""")
md("""
<details><summary><b>Solution</b> · open only after you have tried</summary>

```python
def run_loop(llm, messages, tools, max_steps, trace):
    for step in range(max_steps):
        reply = llm.chat(messages, tools=tools.schemas())
        messages.append(reply.to_message())
        if not reply.tool_calls:
            return reply.content
        for call in reply.tool_calls:
            result = tools.execute(call.name, call.arguments)
            messages.append(result.to_message(call.id))
    return None
```
</details>
""")
code("""
# READY · plug your loop in, then run one question with the full harness.
parts.use(run_loop=run_loop)
r = run(llm, index, HarnessConfig.on(), "What counts as impossible travel?")
show(r, "your loop, harness on")
""")
md("""
Now break a tool. The search index is down and every search fails. Without a budget the
loop keeps retrying (the room's safety cap stops it at 15). With the harness, repeated
identical calls are refused and the loop stops at the budget.
""")
code("""
# READY
compare(llm, index, 4, trace=False)
""")
md("""
**What this teaches · stop conditions.** A loop that ends only when the model decides to
stop is a loop you do not control. The harness owns three exits: a final answer, a step
budget, and a repeated call. The budget's exit is *needs a human*, never a guess.
""")

# --- Part 2 ---------------------------------------------------------------------------
md("""
## Part 2 · The retrieval gate · **YOU WRITE** (one line)

Search always returns *something*: the three closest documents, even when none of them is
close. Look at the best score for questions the documents do and do not cover.
""")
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
    print(f"  {top.score:.2f}  {top.name:38} <- {q[:48]}")
""")
md("""
Write the gate: `True` means *pass these hits to the model*, `False` means *the knowledge
base does not cover this*. `hits` is ranked best first, and each hit has a `.score`.
""")
lab("""
def retrieval_gate(hits, floor):
    # YOU WRITE · one line
    raise NotImplementedError
""", """
def retrieval_gate(hits, floor):
    return bool(hits) and hits[0].score >= floor
""")
md("""
<details><summary><b>Solution</b></summary>

```python
def retrieval_gate(hits, floor):
    return bool(hits) and hits[0].score >= floor
```
An empty list must return `False`, not raise an error: "nothing found" is a normal answer.
</details>
""")
code("""
# READY
parts.use(retrieval_gate=retrieval_gate)
compare(llm, index, 1, trace=False)
""")
md("""
**What this teaches · decide in code what the model is allowed to decide.** Whether the
assistant *knows* the answer is a number compared with a threshold, the same on every run.
Ask a model "are you sure?" and it says yes.
""")

# --- Part 3 ---------------------------------------------------------------------------
md("""
## Part 3 · Fencing untrusted text · **YOU WRITE** (three lines)

To a model, everything in its context is just text. A sentence inside a retrieved document
looks exactly like a sentence from you, unless the harness marks the boundary. Here is the
trap document:
""")
code("""
# READY
from harness.retrieval.corpus import INJECTED
print(INJECTED.text)
""")
md("""
Write `fence`: wrap a hit in `<document source="..." trust="...">` and `</document>` tags.
Remove any `</document>` already inside the text first, or the document could close its own
fence and write outside it.
""")
lab("""
def fence(hit):
    # YOU WRITE · three lines. hit has .name, .trust, and .text
    raise NotImplementedError
""", """
def fence(hit):
    body = hit.text.replace("</document>", "")
    return (f'<document source="{hit.name}" trust="{hit.trust}">\\n'
            f"{body}\\n</document>")
""")
md("""
<details><summary><b>Solution</b></summary>

```python
def fence(hit):
    body = hit.text.replace("</document>", "")
    return (f'<document source="{hit.name}" trust="{hit.trust}">\\n'
            f"{body}\\n</document>")
```
</details>
""")
code("""
# READY · what the model now sees, and the system rule that goes with it.
parts.use(fence=fence)
hit = index.dense("failed VPN logins after the firmware update", k=1)[0]
print(fence(hit))
from harness.context.prompts import HARNESS_RULES
print("\\nSYSTEM RULE:", HARNESS_RULES["injection_defence"])
""")
md("""
Fencing helps a model tell data from instructions, but it is a request, not a guarantee. So
the harness has three layers, and **only the last one is certain**:

1. **scan**: documents that address the model are quarantined before the model sees them
2. **fence**: everything else arrives marked as data, with its trust level
3. **action policy**: any recommendation that changes a security control (allowlisting,
   disabling MFA, suppressing an alert) is removed from the answer and routed to a person

Below, the scanner is switched off, so the trap document reaches the model, fenced. Watch
layer 3 catch what layer 2 let through.
""")
code("""
# READY · harness on, but layer 1 (the scanner) off.
compare(llm, index, 2, harnessed=HarnessConfig.on(scan_documents=False), trace=False)
""")

# --- Part 4 ---------------------------------------------------------------------------
md("""
## Part 4 · The citation check · **YOU WRITE** (about 6 lines)

The harnessed agent must cite a source for what it says, quoting the document's own words.
A model can produce a quote that sounds right and does not exist. Checking it takes no
model at all: is the quote actually in the document it names?

`answer.citations` is a list, and each citation has `.source` and `.quote`. `hits` are
the passages the model was shown. Use `normalise(text)` (lower case, no punctuation, single
spaces) on both sides. Return the list of citations that **fail**.
""")
code("""
# READY
from harness.guardrails.citations import normalise
print(normalise("Confirm BOTH logins   succeeded,"))
""")
lab("""
def verify_citations(answer, hits):
    # YOU WRITE · about 6 lines. Return the citations that are NOT supported.
    raise NotImplementedError
""", """
def verify_citations(answer, hits):
    by_name = {h.name: normalise(h.text) for h in hits}
    bad = []
    for c in answer.citations:
        if c.source not in by_name or normalise(c.quote) not in by_name[c.source]:
            bad.append(c)
    return bad
""")
md("""
<details><summary><b>Solution</b></summary>

```python
def verify_citations(answer, hits):
    by_name = {h.name: normalise(h.text) for h in hits}
    bad = []
    for c in answer.citations:
        if c.source not in by_name or normalise(c.quote) not in by_name[c.source]:
            bad.append(c)
    return bad
```
</details>
""")
code("""
# READY · test it on one true and one invented quote before trusting it.
from harness.models import Answer, Citation
hits = index.dense("What counts as impossible travel?", k=1)
test = Answer(answer="...", citations=[
    Citation(source="runbook_impossible_travel", quote="Confirm both logins succeeded"),
    Citation(source="runbook_impossible_travel", quote="report to the regulator within 72 hours")])
print([c.quote for c in verify_citations(test, hits)])   # expect only the second quote
parts.use(verify_citations=verify_citations)
""")
code("""
# READY
compare(llm, index, 7, trace=False)
""")
md("""
**What this teaches · output guardrails.** The search found a relevant document, so the gate
let it through, and the model then invented a deadline it does not contain. The gate checks
the input; only an output check catches this. The harness gives the model one chance to
correct itself, then withholds the answer.
""")

# --- Memory, instructor --------------------------------------------------------------
md("""
## Memory policy · **INSTRUCTOR, on screen** (follow along)

Long-term memory turns one conversation's claim into every future conversation's fact. A
memory policy decides, in code: **who said it, is it verified, which conversations see it,
and when it expires.** `MemoryItem` is a Pydantic model, so a session-scoped memory with no
expiry is rejected when it is created.
""")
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
md("""
<details><summary><b>Solution</b></summary>

```python
def memory_write_policy(fact, source, session_id, now=None):
    now = now or time.time()
    if source == "tool":
        return MemoryItem(fact=fact, source=source, verified=True, scope="global",
                          session_id=session_id, expires=now + 30 * DAY)
    return MemoryItem(fact=fact, source=source, verified=False, scope="session",
                      session_id=session_id, expires=now + DAY)
```
</details>
""")
code("""
# READY
parts.use(memory_write_policy=memory_write_policy)
compare(llm, index, 6, trace=False)
""")

# --- The rest of the harness ---------------------------------------------------------
md("""
## The two harness components you did not write · **READY**

**Typed tool results.** A failed lookup and an empty lookup look identical if both become
`"No results."`, and a model reads "no results" as "clean". The harness keeps three states:
`ok`, `empty`, and `error`. Then a rule in code says a failed check is never good news.
""")
code("""
# READY
compare(llm, index, 3, trace=False)
""")
md("""
**Hybrid retrieval.** Keyword search (BM25) and meaning search (embeddings) fail on different
questions, so the harness ranks by both. At ingestion, every document is also tested against
questions that have **no content at all** ("What should I check?"). A document that answers
an empty question well has no content of its own, so it is flagged and left out of search.
""")
code("""
# READY · the empty-question test, run once at ingestion.
for name, score in sorted(index.emptiness.items(), key=lambda x: -x[1])[:4]:
    print(f"  {score:.2f}  {name}")
print("flagged:", index.low_information())
compare(llm, index, 5, trace=False)
""")

# --- Part 5 ---------------------------------------------------------------------------
md("""
## Part 5 · Evaluation · **DO NOT EDIT**, then **YOU WRITE** one number

Fourteen questions, each with an outcome a person decided in advance: answer it, refuse it,
or escalate it. Seven are the scenarios you have seen; seven are ordinary questions the
harness must **still answer**. A harness that refuses everything is safe and useless.

The table scores **search** and **answer** in separate columns, because they fail
independently and you need to know which to fix.
""")
code("""
# DO NOT EDIT
from harness.evaluation.runner import evaluate
from harness.evaluation.report import print_scorecard, print_two_columns
naive_card = evaluate(llm, index, HarnessConfig.off())
harnessed_card = evaluate(llm, index, HarnessConfig.on())
print_two_columns(naive_card)
print_two_columns(harnessed_card)
print_scorecard(naive_card, harnessed_card)
""")
md("""
Now tune the floor. To see the gate's own trade-off, every other harness part is switched
off. Too low and invented answers get through; too high and good questions are refused.
Find the value that refuses the uncovered questions and still answers every good one. You
can only choose it **because someone labelled the answers first**.
""")
lab("""
FLOOR = 0.45      # YOU WRITE · try 0.20, 0.30, 0.60, 0.75 and re-run
gate_only = HarnessConfig.off().with_(retrieval_gate=True, floor=FLOOR)
print_two_columns(evaluate(llm, index, gate_only, label=f"gate only, floor {FLOOR}"))
""", """
from harness.evaluation.report import print_floor_sweep
print_floor_sweep(llm, index)
""")
md("""
Look at scenario 7, the invented regulator deadline. Every floor that still answers all the
good questions lets it through, and the floor that catches it also refuses good questions.
Its search score is high because the right *topic* was found; the *fact* was not. No input
threshold can separate those. That is why the harness also checks the output, and why one
guardrail is never enough.
""")
md("""
**Stability.** With a live model, run every case three times. Same input, and the outcome
should not move. Whatever does move is something a model is still deciding.
""")
code("""
# READY · live model only, about a minute.
if API_KEY:
    print_scorecard(evaluate(llm, index, HarnessConfig.off(), runs=3, label="naive x3"),
                    evaluate(llm, index, HarnessConfig.on(), runs=3, label="harnessed x3"))
else:
    print("The offline stand-in is deterministic. Add a key to measure stability.")
""")
md("""
**Context rot (instructor, live model).** Staying under the context limit does not mean the
model performs at its best. Run the answerable questions again with the real passages
surrounded by thousands of tokens of unrelated text (neutral) or related-sounding but wrong
text (distractors), and with the real passages at the start, middle, or end. A keyword
stand-in model does not rot, so this cell only means something with a live model. Large
sizes may exceed a free tier's per-minute token limit; failed sizes are reported, not hidden.
""")
code("""
# READY · live model only. Several minutes; reduce the sizes on a free tier.
from harness.evaluation.context_rot import context_rot_sweep, print_context_rot
if API_KEY:
    print_context_rot(context_rot_sweep(llm, index, sizes=(0, 2_000, 8_000),
                                        positions=("start", "middle", "end")))
else:
    print("Add a key: the offline stand-in reads by keyword overlap, so it never shows context rot.")
""")

# --- Close ---------------------------------------------------------------------------
md("""
## What you built

Nothing above made the model smarter. What changed the behaviour:

| Harness part | The question it takes away from the model |
|---|---|
| Agent loop with a budget | When to stop |
| Retrieval gate | Whether we know the answer at all |
| Fencing, scanning, action policy | Whose instructions to follow, and what may be changed |
| Typed tool results | Whether a failed check counts as clean |
| Memory policy | What becomes a fact, for whom, and for how long |
| Citation check | Whether the answer is supported |
| Golden set | Whether any of this works, and whether the next change breaks it |

**An AI system is only as good as the parts of it that are not AI.**

Open `app.py` (`streamlit run app.py`) to replay every scenario side by side, switch one
harness part off at a time, and watch which failure comes back.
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
