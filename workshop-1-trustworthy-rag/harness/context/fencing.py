# Part 3 · Fence untrusted text so the model can tell data from instructions.
# Reference versions; participants write fence() in the notebook.

def fence(doc):
    body = doc.page_content.replace("</document>", "")
    return (f'<document source="{doc.metadata["name"]}" trust="{doc.metadata["trust"]}">\n'
            f"{body}\n</document>")

def unfenced(doc):
    # The naive rendering: document text pasted in with only its name in brackets.
    return f"[{doc.metadata['name']}]\n{doc.page_content}"
