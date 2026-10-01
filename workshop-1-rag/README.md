# Workshop 1: Teaching a model your own knowledge

**10:00 am – 12:00 pm · Hands-on · Led by Shady Hamrouny**

You build an assistant that answers security questions from a small set of documents.
Then you watch it give a confident answer that is completely false. Then you stop it,
not with a cleverer prompt, but with a fixed rule in code whose setting you choose.

## Files

| File | Purpose |
|---|---|
| [`session1_rag.ipynb`](session1_rag.ipynb) | The workshop notebook. Work through it top to bottom. |
| [`requirements.txt`](requirements.txt) | Libraries, if you run it outside Colab. |
| [`slides/`](slides/) | The session slides. |

## Before you start

- A laptop with a browser. Two or three people can share one.
- Basic programming: variables, loops, and functions. Every step is explained.
- A free API key from [console.groq.com](https://console.groq.com/keys), which you
  create during the first 20 minutes.

## How the notebook works

Every cell carries a badge:

| Badge | Meaning |
|---|---|
| **READY** | Already written. Read it, run it, move on. |
| **YOU WRITE** | You fill it in. Never more than a few lines. |
| **DO NOT EDIT** | The scoring harness. Changing it makes your results meaningless. |
| **Solution** | Collapsed. Open it only after you have tried. |

## The two hours

| Time | Block | Steps | What you learn |
|---|---|---|---|
| 0:00 – 0:20 | What retrieval is (no code) | — | Why a model needs your data |
| 0:20 – 0:55 | Build a working assistant | 1 – 5 | Search, answer, and a fixed output shape |
| 0:55 – 1:15 | Break it on purpose | 6 – 8 | Error signalling, feature selection, fault isolation |
| 1:15 – 1:45 | Let a number decide, not the model | 9 – 11 | Deterministic control flow, test data, citations |
| 1:45 – 2:00 | Production reality and questions | — | |

## What you leave with

1. A **score threshold** that decides whether the model is asked at all.
2. A **fixed output shape** enforced by code, not by asking nicely.
3. An **explicit refusal path**, because a model will not refuse unless it is allowed to.
4. **Six known answers**, without which none of the above could have been tuned.

**Stack:** LangChain, Pydantic, sentence-transformers (local embeddings), and Groq's
free API.
