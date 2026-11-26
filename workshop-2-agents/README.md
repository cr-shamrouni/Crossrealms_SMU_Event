# Workshop 2: From Model to Harness

**12:50 – 2:50 pm · Hands-on labs · Led by Sadok Barbouche**

A model on its own only turns messages into a message. An agent is a model plus a
**harness**: the prompt, tools, skills, memory, context management, subagents and
approvals around it. In this session you build that harness in LangChain and LangGraph,
run it on a hosted model and on a local one, and then learn why an agent that writes
code must never run it on your machine.

The scenario is a SOC alert-triage agent, inspired by **MSOC**, CrossRealms' AI-assisted
SOC. The sandboxing part is inspired by **ASM**, our attack surface management agent.

## Files

| File | Purpose |
|---|---|
| [`session2_agent.ipynb`](session2_agent.ipynb) | The workshop notebook. Work through it top to bottom. |
| [`slides/`](slides/) | The session slides. |

When you run the notebook, it writes these next to itself:

| Generated | What it holds |
|---|---|
| `soc_intel_mcp.py` | A small MCP server with two tools (`lookup_cve`, `get_asset`) |
| `skills/soc-alert-triage/SKILL.md`, `skills/asm-exposure-review/SKILL.md` | Playbooks the agent loads on demand |

## What you build

The slides follow the notebook part by part. Each slide names the notebook section it
belongs to, and a strip at the bottom says what to run or what to look for.

| Part | You build | Min |
|---|---|---|
| 0 | Setup and the model | 4 |
| 1 | Messages, tools, and the agent loop by hand (the harness in 12 lines) | 9 |
| 2 | A triage agent with `create_agent`, streamed live; a `StateGraph`; tools served over **MCP** | 19 |
| 3 | A subagent that takes the heavy log reading off the main agent | 7 |
| 4 | The whole harness: prompt, tools, skills, memory, context, subagents, human approval | 21 |
| 5 | The same harness on a **local model** (Ollama or vLLM) | 7 |
| 6 | Why agent code needs a sandbox, then a coding agent in an E2B microVM | 14 |
| | Wrap-up and questions | 9 |

The slides also hold one bonus slide that is not in the notebook: swarms of peer agents
(`pip install langgraph-swarm`).

## Setup

Everything runs in one notebook. The first code cell installs the libraries.

1. **Required:** an [OpenRouter](https://openrouter.ai) API key (Settings, Keys). Paste it
   when the notebook asks, or set `OPENROUTER_API_KEY`. Never commit it.
2. **Optional:** an [E2B](https://e2b.dev) key for the real sandbox in Part 6 (free Hobby
   tier). Without one the notebook falls back to a subprocess that is **not** isolated.
3. **Optional:** a local model for Part 5. Without one those cells are skipped.

The easiest way to run it is [Google Colab](https://colab.research.google.com). To run it
locally you need Python 3.10 or later and Jupyter.

| Variable | Default | Effect |
|---|---|---|
| `OPENROUTER_API_KEY` | asked at run time | Key for the hosted model |
| `OPENROUTER_MODEL` | `openai/gpt-4o-mini` | Any tool-calling model on openrouter.ai. A `:free` model costs nothing but is rate-limited. |
| `LOCAL_LLM` | unset | `ollama` or `vllm`: runs Part 5 |
| `OLLAMA_MODEL` | `qwen3:8b` | Model for `LOCAL_LLM=ollama` |
| `VLLM_URL`, `VLLM_MODEL`, `VLLM_API_KEY` | `http://localhost:8000/v1`, required, `EMPTY` | Server for `LOCAL_LLM=vllm` |
| `E2B_API_KEY` | asked at run time | Selects the E2B microVM |
| `WORKSHOP_SANDBOX` | `e2b` if a key is set, else `local` | `e2b`, `agvisor` (gVisor on a Linux host with Docker) or `local` |
| `AGVISOR_HOST` | unset | Host for the agvisor runner |

## Take-home points

1. **Tools are an API for a model.** Clear docstrings, typed arguments, read-only by default.
2. **MCP makes tools portable,** and its tool descriptions are part of your prompt: review them.
3. **Protect the context.** Delegate heavy reading to subagents; load skills when needed.
4. **The model can be yours.** Ollama or vLLM, same harness, data stays inside.
5. **Agent code never runs on the host.** gVisor or a microVM, offline by default, with limits and an expiry.

All alerts, IPs, users and scan results are simulated. IPs come from the documentation
ranges (`192.0.2.0/24`, `198.51.100.0/24`, `203.0.113.0/24`).

**Stack:** LangChain, LangGraph, `langchain-mcp-adapters`, OpenRouter, E2B, and optionally
Ollama or vLLM.
