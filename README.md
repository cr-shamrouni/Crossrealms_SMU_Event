# Cybersecurity + AI Master Class

Workshop material for the master class delivered by **CrossRealms International**
with South Mediterranean University (SMU), Tunis, on **Saturday 24 October 2026**.

Most AI workshops show a model working. These two show one failing, and then fix it
with ordinary code. The idea that runs through both sessions:

> An AI system is only as good as the parts of it that are not AI.

---

## What is inside

| Folder | Session | Format | Laptop |
|---|---|---|---|
| [`workshop-1-rag/`](workshop-1-rag/) | **Teaching a model your own knowledge.** Build a retrieval assistant, watch it invent an answer, then stop it with a threshold you choose. | Hands-on | Required |
| [`workshop-2-agents/`](workshop-2-agents/) | **Agents, and the rules that keep them predictable.** An alert-triage agent where the model explains and the code decides. | Live demonstration and group exercise | Optional |

Each workshop folder follows the same layout:

```
workshop-N-<topic>/
├── README.md            what the session covers and how to run it
├── session*.ipynb       the workshop notebook
├── requirements.txt     libraries, for running outside Colab
└── slides/              the session slides
```

## Getting started

**In the browser (recommended, nothing to install)**

1. Open [Google Colab](https://colab.research.google.com), then **File → Open notebook → GitHub**.
2. Paste this repository's URL and pick the notebook for your session.
3. Create a free API key at [console.groq.com](https://console.groq.com/keys) and paste
   it into the setup cell when the notebook asks.

**On your own machine** (Python 3.10 or later)

```bash
cd workshop-1-rag                  # or workshop-2-agents
python -m venv .venv
.venv\Scripts\activate             # Windows. On macOS or Linux: source .venv/bin/activate
pip install -r requirements.txt jupyter
jupyter notebook
```

Keep your API key to yourself. Never commit a notebook with the key still in it.

## The day

| Time | Session | Led by |
|---|---|---|
| 9:00 – 10:00 am | Welcome and opening talk | Usama Houila, Chief Executive Officer |
| 10:00 am – 12:00 pm | Workshop 1: retrieval (hands-on) | Shady Hamrouny |
| 12:00 – 12:50 pm | Buffet break and networking | |
| 12:50 – 2:50 pm | Workshop 2: agents (demonstration) | Sadok Barbouche |
| 2:50 – 3:00 pm | Closing words and group photo | |

## Glossary

| Term | Meaning |
|---|---|
| **SOC** | Security Operations Centre: the team that watches alerts and decides which ones matter. |
| **RAG** | Retrieval-Augmented Generation: find your relevant documents first, then let the model answer using only those. |
| **Agent** | A model that can call tools (functions) instead of only writing text. |
| **MCP** | Model Context Protocol: a standard way to offer tools to a model, so each new system does not need a custom integration. |
| **Embedding** | A list of numbers that represents a piece of text. Similar text gets similar numbers. |

## Data and safety

- **No client or company data.** All documents are public material or short case notes
  written for this event. All example addresses use reserved documentation ranges
  (`192.0.2.0/24`, `198.51.100.0/24`, `203.0.113.0/24`, `example.com`).
- **Any address shown as "known bad" comes from a public threat feed and may be
  genuinely hostile.** Look it up. Never connect to it.
- Public sources used in the material: Splunk Security Content (Apache-2.0), GuardSight
  playbook battle cards (MIT), PagerDuty incident response docs (Apache-2.0), MITRE
  ATT&CK®, and the operators of the public reputation feeds.

---

© 2026 CrossRealms International · *A Security first company*
