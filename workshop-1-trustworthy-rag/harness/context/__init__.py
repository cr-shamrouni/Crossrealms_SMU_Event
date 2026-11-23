"""Context: deciding exactly what goes into the model's context window.

prompts.py   the core prompt, one extra rule per harness switch, and the retry message
fencing.py   Part 3: mark retrieved text as data, with its source and trust level
budget.py    measure the window, and compact it before it overflows
"""
