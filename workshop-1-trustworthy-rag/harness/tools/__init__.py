"""Tools: what the model may ask the harness to do, and how each request is handled.

catalogue.py    the tool list: name, description, argument contract, implementation
registry.py     runs requests: validation, typed errors, repeated-call detection, tracing
search.py       search_runbooks (retrieval, gate, injection defence)
reputation.py   lookup_ip_reputation (frozen threat list)
remember.py     remember (goes through the memory write policy)
"""
