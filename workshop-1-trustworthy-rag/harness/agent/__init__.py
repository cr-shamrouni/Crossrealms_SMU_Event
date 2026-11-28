"""The agent: LangChain's loop, and the harness around it.

agent.py       create_agent with the harness as middleware; one run, start to finish
middleware.py  Part 1: NoRepeatedCalls, a brake on the loop
rules.py       every decision made after the model; no model runs there
"""
