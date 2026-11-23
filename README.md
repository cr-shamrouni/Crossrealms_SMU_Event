# Building Trustworthy RAG Assistants for Security Teams

**Retrieval, guardrails, and evaluation** · A hands-on lab by **CrossRealms International**,
led by Shady Hamrouny, AI Engineer.

A retrieval-augmented generation (RAG) assistant for a security operations centre (SOC)
analyst, built twice: once with nothing around the model, and once with a **harness**, the
code that decides what the model sees, what it may do, what it remembers, and whether its
answer is allowed out. Same model, same documents, same tools, same prompt. Every difference
you see is the harness.

> An AI system is only as good as the parts of it that are not AI.

## What is inside

Everything lives in [`workshop-3-trustworthy-rag/`](workshop-3-trustworthy-rag/):

| Path | What it is |
|---|---|
| `trustworthy_rag.ipynb` | The lab notebook, in five parts. Start here. |
| `app.py` | Side-by-side demo: the naive and the harnessed agent on the same question |
| `harness/` | The harness, one folder per component (retrieval, context, tools, memory, guardrails, evaluation, tracing) |
| `slides/` | The presentation. Open `slides/index.html` in a browser; it works offline. |
| `data/` | The document set, the labelled questions, and a frozen threat list |
| `tests/` | Offline tests. No key and no network needed. |

Full instructions are in the [workshop README](workshop-3-trustworthy-rag/README.md).

## Getting started

**In the browser (recommended):** open the notebook in [Google Colab](https://colab.research.google.com)
(File → Open notebook → GitHub), and paste a free key from
[console.groq.com/keys](https://console.groq.com/keys) when the notebook asks. Without a key,
the notebook uses an offline stand-in model.

**On your own machine** (Python 3.10 or later):

```bash
cd workshop-3-trustworthy-rag
python -m venv .venv
.venv\Scripts\activate             # macOS or Linux: source .venv/bin/activate
pip install -r requirements.txt jupyter
jupyter notebook trustworthy_rag.ipynb
```

Keep your API key to yourself. Never commit a notebook with the key still in it.

## Data and safety

- **No client or company data.** The documents are short public-style runbooks and invented
  case notes written for this lab.
- **All IP addresses come from ranges reserved for documentation** (`192.0.2.0/24`,
  `198.51.100.0/24`, `203.0.113.0/24`) and all email domains are `example.com`. The threat
  list is synthetic.

## Glossary

| Term | Meaning |
|---|---|
| **SOC** | Security Operations Centre: the team that watches alerts and decides which ones matter |
| **RAG** | Retrieval-Augmented Generation: find the relevant documents first, then let the model answer using only those |
| **Agent** | A model in a loop that can call tools (functions) instead of only writing text |
| **Harness** | The code around a model that decides what it sees, what it may do, what it remembers, and whether its answer is allowed out |
| **Context window** | Everything the model can see in one call. It remembers nothing else. |
| **Prompt injection** | Text that tries to give the model instructions. *Indirect* injection arrives inside a document or tool result, not from the user. |
| **Guardrail** | A check in code, before or after the model, that does not depend on the model's judgement |
| **Golden set** | Questions whose correct outcomes a person decided in advance. Without them there is no score. |

---

© 2026 CrossRealms International · *A Security first company*
