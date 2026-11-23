# Part 1 · The agent loop. Reference version; participants write their own in the notebook.


def run_loop(llm, messages, tools, max_steps, trace):
    for step in range(max_steps):
        reply = llm.chat(messages, tools=tools.schemas())
        messages.append(reply.to_message())
        if not reply.tool_calls:
            return reply.content
        for call in reply.tool_calls:
            result = tools.execute(call.name, call.arguments)
            messages.append(result.to_message(call.id))
    return None   # budget exhausted: the harness decides what happens next
