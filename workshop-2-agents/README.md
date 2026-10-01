# Workshop 2: Agents, and the rules that keep them predictable

**12:50 – 2:50 pm · Live demonstration and group exercise · Led by Sadok Barbouche**

A security alert goes through an agent that looks up evidence with three tools and
writes an explanation. Run the same alert twice and the model's verdict can change.
The session shows how to take every decision that must be the same twice away from
the model and put it in plain code.

You do not need to type anything. The notebook is driven on the projector, and there
is a paper exercise in the fifth block. It is here so you can run it yourself afterwards.

## Files

| File | Purpose |
|---|---|
| [`session2_agent.ipynb`](session2_agent.ipynb) | The demonstration notebook. |
| [`requirements.txt`](requirements.txt) | Libraries, if you run it outside Colab. |
| [`slides/`](slides/) | The session slides. |

When you run the notebook, it writes five Python files next to itself:

| Generated file | What it holds |
|---|---|
| `tools.py` | The three tools: address reputation, similar past cases, runbook search |
| `models.py` | Pydantic shapes for the incoming alert, the model's analysis, and the final verdict |
| `rules.py` | **Every decision that must be the same twice. The model never runs in this file.** |
| `pipeline.py` | The LangGraph steps, including the three lookups that run at the same time |
| `main.py` | A FastAPI wrapper that turns the pipeline into a web service (appendix) |

## The two hours

| Time | Block | What you learn |
|---|---|---|
| 0:00 – 0:15 | From a model that talks to one that acts | Tools and MCP |
| 0:15 – 0:40 | One alert, start to finish | The live run |
| 0:40 – 1:00 | The same alert, again | Reproducibility |
| 1:00 – 1:30 | **The rules that took the decision away** (`rules.py`) | Separation of concerns, result types, fail-safe defaults |
| 1:30 – 1:50 | Where does the correct answer come from? | Ground truth and evaluation |
| 1:50 – 2:00 | Questions | |

## Who decides what

| | Model | Code |
|---|---|---|
| Reads the alert and writes the explanation | ✔ | |
| Suggests a verdict (logged, never used) | ✔ | |
| **Sets the verdict** | | ✔ |
| **Decides who gets woken up** | | ✔ |
| **Orders the queue** | | ✔ |

**Stack:** LangGraph, LangChain, Pydantic, FastAPI, and Groq's free API.
