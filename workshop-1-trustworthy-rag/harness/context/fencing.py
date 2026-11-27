# Part 3 · Fence untrusted text so the model can tell data from instructions.
# Reference versions; participants write fence() in the notebook.


def fence(hit):
    body = hit.text.replace("</document>", "")
    return (f'<document source="{hit.name}" trust="{hit.trust}">\n'
            f"{body}\n</document>")


def unfenced(hit):
    # The naive rendering: document text pasted in with only its name in brackets.
    return f"[{hit.name}]\n{hit.text}"
