"""Tracing: every model call, tool call, and guardrail decision, recorded as data.

observed.py   wraps the model to record each call and its context breakdown
(The Trace and Event models are in models/tracing.py; console.py and app.py display them.)
"""
