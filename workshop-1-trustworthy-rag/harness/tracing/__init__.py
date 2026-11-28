"""Tracing: every model call, tool call, and guardrail decision, recorded as data.

middleware.py   the outermost middleware: records each call and its tokens
(The Trace and Event models are in models/tracing.py; console.py and app.py display them.)
"""
