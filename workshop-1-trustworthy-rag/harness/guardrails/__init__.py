"""Guardrails: checks in code, before and after the model, that never ask the model's opinion.

injection.py   layer 1: quarantine documents that address the model
actions.py     layer 3: high-impact actions are removed and routed to a person
citations.py   Part 4: every quote must exist in a retrieved document
secrets.py     credential redaction
(Layer 2, fencing, lives in context/fencing.py: it shapes what the model sees.)
"""
