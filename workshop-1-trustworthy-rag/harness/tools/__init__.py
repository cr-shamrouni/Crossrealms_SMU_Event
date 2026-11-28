"""Tools: what the model may ask the harness to do, and how each request is handled.

catalogue.py    the tool list; LangChain builds each schema from its Pydantic arguments
search.py       search_runbooks (retrieval, gate, injection defence)
reputation.py   lookup_ip_reputation (frozen threat list)
remember.py     remember (goes through the memory write policy)
common.py       record a failure and render the typed result
guard.py        middleware: failures LangChain catches become typed errors too
"""
