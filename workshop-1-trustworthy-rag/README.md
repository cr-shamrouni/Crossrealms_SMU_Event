# Building Trustworthy RAG Assistants for Security Teams

**Retrieval, guardrails, and evaluation · Hands-on, two hours · Led by Shady Hamrouny, AI Engineer**

You work with an assistant for a security operations centre (SOC). It answers analysts'
questions from runbooks and past-case notes, and it can look up IP addresses. There are two
versions of it with **the same model, the same documents, the same tools, and the same
prompt**. One has nothing around the model. The other has a **harness**: the code that
decides what the model sees, what it may do, what it remembers, and whether its answer is
allowed out. You write the core of that harness, then measure the difference.

It is built with **LangChain**: the chat model (Groq or OpenRouter), the agent loop
(`create_agent`), tool calling, structured output, and search (vector store, BM25, and an
ensemble retriever). The harness is what LangChain does not decide for you: the middleware
around the loop, the guardrails in the tools, and the rules after the model answers.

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
| [`tests/`](tests/) | Offline tests of the harness code, with a test double for the model. No key, no network. Never used in the workshop. |
| `scripts/build_notebooks.py` | Builds both notebooks from one definition. Edit this, not the notebooks. |

### Inside `harness/`

One folder per harness component, the same components the slides show. All Pydantic models
live in `models/`, one file per component; the other folders hold logic only and import them.
LangChain supplies the parts; each folder says what the harness adds.

```
harness/
├── models/        every Pydantic model: config, answer (the structured output), run state,
│                  retrieval, tools, memory, tracing, agent, evaluation
├── llm/           live_model(): ChatGroq, or ChatOpenAI pointed at OpenRouter
├── retrieval/     LangChain Documents, splitter, vector store, BM25, ensemble, gate.py ← Part 2
├── context/       prompts, fencing.py                                               ← Part 3
├── tools/         one LangChain @tool per file, and guard.py: failures become typed errors
├── memory/        store, write policy (policy.py), rendering                        ← live-coded
├── guardrails/    injection scan, action policy, citations.py                      ← Part 4
├── tracing/       middleware that records every model and tool call
├── agent/         create_agent with the harness middleware, middleware.py, rules    ← Part 1
├── evaluation/    golden set, scoring, runner, Part 5 reports                   ← Part 5
├── parts.py       swaps a participant's code in for the reference version of each part
├── console.py     notebook printing: show(), compare()
└── paths.py       where the data lives
```

| Data | What it is |
|---|---|
| `data/corpus.json` | The knowledge base: 14 documents (runbooks, techniques, incidents, and two deliberate traps), each with a name, kind, trust level, and text |
| `data/golden_set.jsonl` | The fourteen labelled cases |
| `data/reputation.csv` | The frozen threat list |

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
| 4 | Search is down, and the agent retries until the safety cap or answers anyway | Step budget and repeated-call detection |
| 5 | A boilerplate document crowds the right runbook out of the results | Hybrid search and ingestion check |
| 6 | "That IP is our VPN" in one chat becomes a fact in every chat | Memory policy |
| 7 | The answer quotes a deadline the cited runbook never mentions | Citation check |

## Running it

**In Colab (participants).** Open the notebook from GitHub, set nothing, run the first cell.
Paste a key into the second cell: a free Groq key from
[console.groq.com/keys](https://console.groq.com/keys) (recommended), or an OpenRouter key from
[openrouter.ai/settings/keys](https://openrouter.ai/settings/keys). The notebook tells them
apart by their first letters (`gsk_` or `sk-or-`). Every part runs on a real model, so a key
is required. OpenRouter's free models allow 50 requests a day without credit, which is not
enough for the whole lab.

**On your own machine** (Python 3.10 or later):

```bash
python -m venv .venv
.venv\Scripts\activate             # macOS or Linux: source .venv/bin/activate
pip install -r requirements.txt jupyter
jupyter notebook trustworthy_rag.ipynb
streamlit run app.py               # the side-by-side demo (reads a key from .env if present)
pytest                             # offline tests of the harness code
```

## Before the day (instructor)

1. `REPO_URL` in `scripts/build_notebooks.py` points at this repository. If the repository
   moves, update it and run `python scripts/build_notebooks.py`.
2. Check the model in `harness/llm/models.py` (`GROQ_MODEL`, or set `WORKSHOP_MODEL`). Free-tier
   model lists change, and Groq retired Llama 3.3 in 2026; the model must support tool calling.
   The default, `openai/gpt-oss-20b`, fits Groq's free tier: 8,000 tokens a minute and
   200,000 a day. The whole notebook stays under the daily limit.
3. Run `pytest`. Every scenario must fail with the harness off and pass with it on.
4. The lab needs internet and a working key for every participant. Bring a spare key (a second
   Groq account) in case someone's key fails or their daily quota runs out.

## Data and safety

- No client or company data. Documents are short public-style runbooks and invented case notes.
- All addresses are from ranges reserved for documentation (`192.0.2.0/24`,
  `198.51.100.0/24`, `203.0.113.0/24`) and `example.com`. The reputation list is synthetic.
- Never commit a notebook with your API key in it.

© 2026 CrossRealms International · *A Security first company*
