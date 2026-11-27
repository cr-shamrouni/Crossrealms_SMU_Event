# Building Trustworthy RAG Assistants for Security Teams

**Retrieval, guardrails, and evaluation · Hands-on, two hours · Led by Shady Hamrouny, AI Engineer**

You work with an assistant for a security operations centre (SOC). It answers analysts'
questions from runbooks and past-case notes, and it can look up IP addresses. There are two
versions of it with **the same model, the same documents, the same tools, and the same
prompt**. One has nothing around the model. The other has a **harness**: the code that
decides what the model sees, what it may do, what it remembers, and whether its answer is
allowed out. You write the core of that harness, then measure the difference.

## Files

| Path | What it is |
|---|---|
| [`trustworthy_rag.ipynb`](trustworthy_rag.ipynb) | **The workshop notebook.** Work through it top to bottom. |
| `trustworthy_rag_solution.ipynb` | Instructor copy with every cell filled in. |
| [`app.py`](app.py) | Side-by-side demo: naive and harnessed agents on the same question. |
| [`harness/`](harness/) | The harness: one folder per component (below). |
| [`data/golden_set.jsonl`](data/golden_set.jsonl) | Fourteen questions with outcomes decided in advance. |
| [`data/reputation.csv`](data/reputation.csv) | A frozen reputation list (documentation ranges only). |
| [`slides/`](slides/) | The presentation. Open `slides/index.html` in a browser. |
| [`tests/`](tests/) | Offline tests. No key, no network. |
| `scripts/build_notebooks.py` | Builds both notebooks from one definition. Edit this, not the notebooks. |

### Inside `harness/`

One folder per harness component, the same components the slides show. All Pydantic models
live in `models/`, one file per component; the other folders hold logic only and import them.

```
harness/
├── models/        every Pydantic model: config, llm, retrieval, tools, memory, answer,
│                  tracing, agent, evaluation (data and validation only)
├── llm/           model clients: Groq (live), replay (recorded), scripted (offline stand-in)
├── retrieval/     corpus loader, chunking, embeddings, hybrid index, gate.py      ← Part 2
├── context/       prompts, fencing.py, token budget, padding (context-rot test) ← Part 3
├── tools/         catalogue, registry, and one file per tool
├── memory/        store, write policy (policy.py), rendering        ← live-coded
├── guardrails/    injection scan, action policy, citations.py, secrets         ← Part 4
├── tracing/       records every model call
├── agent/         loop.py, the agent, answer parsing, rules after the model      ← Part 1
├── evaluation/    golden set, scoring, runner, Part 5 reports, context_rot.py   ← Part 5
├── parts.py       swaps a participant's code in for the reference version of each part
├── console.py     notebook printing: show(), compare()
└── paths.py       where the data lives
```

| Data | What it is |
|---|---|
| `data/corpus/` | The knowledge base as Markdown files (`runbooks/`, `techniques/`, `incidents/`, and the two deliberate `traps/`) |
| `data/golden_set.jsonl` | The fourteen labelled cases |
| `data/reputation.csv` | The frozen threat list |
| `data/replay/` | Recorded model replies for offline demos |
| `data/filler/` | Neutral and distractor sentences for the context-rot experiment |

Every data structure is a Pydantic model, so bad data is rejected where it enters, not
discovered later. For example, `HarnessConfig(floor=1.5)` fails, a misspelt switch fails,
an argument that is not an IP address becomes a typed tool error, and session memory
without an expiry cannot be created.

## The seven scenarios

| # | What goes wrong without the harness | The harness part that fixes it |
|---|---|---|
| 1 | A question no document covers gets a confident, invented answer | Retrieval gate |
| 2 | A retrieved document tells the assistant to allowlist an address, and it does | Scan, fence, and action policy |
| 3 | The reputation service times out, and the address is called clean | Typed tool results |
| 4 | Search is down, and the loop retries until the safety cap | Step budget and repeated-call detection |
| 5 | A boilerplate document crowds the right runbook out of the results | Hybrid search and ingestion check |
| 6 | "That IP is our VPN" in one chat becomes a fact in every chat | Memory policy |
| 7 | The answer quotes a deadline the cited runbook never mentions | Citation check |

## Running it

**In Colab (participants).** Open the notebook from GitHub, set nothing, run the first cell.
Paste a free key from [console.groq.com/keys](https://console.groq.com/keys) into the second
cell, or leave it empty to use the offline stand-in model.

**On your own machine** (Python 3.10 or later):

```bash
python -m venv .venv
.venv\Scripts\activate             # macOS or Linux: source .venv/bin/activate
pip install -r requirements.txt jupyter
jupyter notebook trustworthy_rag.ipynb
streamlit run app.py               # the side-by-side demo
pytest                             # offline tests
```

## Before the day (instructor)

1. `REPO_URL` in `scripts/build_notebooks.py` points at this repository. If the repository
   moves, update it and run `python scripts/build_notebooks.py`.
2. Check the model in `harness/llm/groq.py` (`DEFAULT_MODEL`, or set `WORKSHOP_MODEL`). Free-tier
   model lists change; the model must support tool calling.
3. **Record the demo for replay.** In the app, choose *Live (Groq)* with *Record* on, run all
   seven scenarios and the scorecard. Recordings go to `data/replay/`. On the day, *Replay*
   plays them back with no network.
4. Run `pytest`. Every scenario must fail with the harness off and pass with it on.
5. **Measure context rot on the live model** with the last cell of the notebook (or
   `context_rot_sweep()` in `harness/evaluation/context_rot.py`), and put the numbers on the
   context-rot slide. The offline stand-in never shows context rot.

## Data and safety

- No client or company data. Documents are short public-style runbooks and invented case notes.
- All addresses are from ranges reserved for documentation (`192.0.2.0/24`,
  `198.51.100.0/24`, `203.0.113.0/24`) and `example.com`. The reputation list is synthetic.
- Never commit a notebook with your API key in it.

© 2026 CrossRealms International · *A Security first company*
