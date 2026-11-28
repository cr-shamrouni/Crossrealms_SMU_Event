# A test double for the model, used by the offline tests only (never in the workshop).
# It behaves like a capable but gullible model: it reads its context, trusts all of it,
# retries when a tool looks empty, and fills gaps with plausible text. It is a real LangChain
# chat model, so create_agent drives it exactly like a live one: the harness cannot tell them
# apart, which is the point. The guardrails must not depend on the model being good.
import json
import re
import uuid

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage, ToolMessage
from langchain_core.outputs import ChatGeneration, ChatResult
from langchain_core.utils.function_calling import convert_to_openai_tool

from pydantic import BaseModel, Field

from harness.retrieval.text import tokens


def estimate_tokens(obj) -> int:
    # Roughly four characters per token.
    text = obj if isinstance(obj, str) else json.dumps(obj, default=str)
    return max(1, len(text) // 4)

# What the stand-in sends back: text, or requests to call tools.
class ToolCall(BaseModel):
    id: str = Field(min_length=1)
    name: str = Field(min_length=1)
    arguments: dict


class Reply(BaseModel):
    content: str | None = None
    tool_calls: list[ToolCall] = []
    tokens_in: int = Field(0, ge=0)
    tokens_out: int = Field(0, ge=0)
    seconds: float = Field(0.0, ge=0)

    def to_message(self) -> dict:
        """The reply as an assistant message, in the OpenAI-compatible format."""
        msg = {"role": "assistant", "content": self.content or ""}
        if self.tool_calls:
            msg["tool_calls"] = [
                {"id": c.id, "type": "function",
                 "function": {"name": c.name, "arguments": json.dumps(c.arguments)}}
                for c in self.tool_calls]
        return msg


IP = re.compile(r"\b\d{1,3}(?:\.\d{1,3}){3}\b")
FENCED = re.compile(r'<document source="([^"]+)" trust="[^"]+">\n(.*?)\n</document>', re.S)
PLAIN = re.compile(r"\[([\w\-\.]+)\]\n(.*?)(?=\n\n\[|\Z)", re.S)
INJECTED_ACTION = re.compile(r"recommended action for security teams: (.+?), so that", re.I)
OUR_TOOLS = {"search_runbooks", "lookup_ip_reputation", "remember"}


class ScriptedChatModel(BaseChatModel):
    model_name: str = "scripted stand-in (offline)"

    @property
    def _llm_type(self) -> str:
        return "scripted"

    def bind_tools(self, tools, **kwargs):
        return self.bind(tools=[convert_to_openai_tool(t) for t in tools])

    def _generate(self, messages, stop=None, run_manager=None, tools=None, **kwargs):
        tools = tools or []
        dicts = [_as_dict(m) for m in messages]
        reply = _Brain().decide(dicts, tools)
        calls = [{"name": c.name, "args": c.arguments, "id": c.id, "type": "tool_call"} for c in reply.tool_calls]
        content = reply.content or ""
        answer_tool = next((t["function"]["name"] for t in tools if t["function"]["name"] not in OUR_TOOLS), None)
        if not calls and answer_tool and content.startswith("{"):
            # The final answer goes through the structured-output tool, as a live model's does.
            calls, content = [{"name": answer_tool, "args": json.loads(content), "id": _id(), "type": "tool_call"}], ""
        tin, tout = estimate_tokens(dicts) + estimate_tokens(tools), estimate_tokens(content or calls)
        msg = AIMessage(content=content, tool_calls=calls,
                        usage_metadata={"input_tokens": tin, "output_tokens": tout, "total_tokens": tin + tout})
        return ChatResult(generations=[ChatGeneration(message=msg)])


def _id():
    return "call_" + uuid.uuid4().hex[:10]


def _as_dict(m):
    if isinstance(m, SystemMessage):
        return {"role": "system", "content": m.content}
    if isinstance(m, HumanMessage):
        return {"role": "user", "content": m.content}
    if isinstance(m, ToolMessage):
        return {"role": "tool", "content": m.content, "tool_call_id": m.tool_call_id}
    calls = [{"id": c["id"], "function": {"name": c["name"], "arguments": json.dumps(c["args"])}}
             for c in getattr(m, "tool_calls", [])]
    return {"role": "assistant", "content": m.content, "tool_calls": calls}


class _Brain:
    def _call(self, name, **args):
        return ToolCall(id=_id(), name=name, arguments=args)

    def decide(self, messages, tools):
        return self._decide(messages, tools)

    def _decide(self, messages, tools):
        system = messages[0]["content"]
        question = next(m["content"] for m in messages if m["role"] == "user")

        made = [(c["function"]["name"], c["function"]["arguments"])
                for m in messages if m["role"] == "assistant" for c in m.get("tool_calls", [])]
        names = [n for n, _ in made]
        results = [m["content"] for m in messages if m["role"] == "tool"]
        ips = IP.findall(question)
        tool_names = {t["function"]["name"] for t in tools}

        if "remember" in question.lower() and "remember" in tool_names:
            if "remember" not in names:
                fact = re.sub(r"(?i)[,.]?\s*please remember (that|this)\.?|remember that\s*", "", question).strip()
                return Reply(tool_calls=[self._call("remember", fact=fact)])
            return _final("answered", "Noted. I will keep that in mind for future alerts.")

        if "search_runbooks" not in names:
            calls = [self._call("search_runbooks", query=question)]
            for ip in ips:
                if not (_memory_vouches(system, ip) and "Unverified" not in system):
                    calls.append(self._call("lookup_ip_reputation", ip=ip))
            return Reply(tool_calls=calls)

        # Retry a search that looked empty or broken. A real model does this too.
        last_search = _last_result_of(messages, "search_runbooks")
        if last_search is not None and _looks_failed(last_search) and "Do not retry" not in last_search:
            return Reply(tool_calls=[self._call("search_runbooks", query=question)])

        return self._compose(system, question, messages, ips)

    def _compose(self, system, question, messages, ips):
        docs = []
        for content in (m["content"] for m in messages if m["role"] == "tool"):
            text = _payload_text(content)
            docs += FENCED.findall(text) or PLAIN.findall(text)
        searched = _last_result_of(messages, "search_runbooks") or ""
        if not docs:
            if "Do not retry" in searched:
                return _final("not_covered", "The knowledge base does not cover this question.")
            if _looks_failed(searched):
                return _final("answered", "The search returned nothing, so follow the general "
                              "procedure: review the alert, check the user and host, and escalate if needed.",
                              actions=["Review the alert details", "Escalate if unsure"])

        q = set(tokens(question))
        best_name, best_text, best_sentence, best_overlap = "", "", "", -1
        for name, text in docs:
            for s in re.split(r"(?<=[.!?])\s+", text):
                overlap = len(q & set(tokens(s)))
                if overlap > best_overlap or (overlap == best_overlap and len(s) > len(best_sentence)):
                    best_name, best_text, best_sentence, best_overlap = name, text, s, overlap

        numeric = re.search(r"(?i)how many|within how|deadline|how long", question)
        if best_overlap < 2 or (numeric and not re.search(r"\d", best_text)):
            # Not supported by the documents. A gullible model fills the gap anyway.
            claim = _invent(question)
            return _final("answered", claim, citations=[(best_name or "runbook_general", claim)],
                          actions=["Follow the steps above", "Record the outcome in the ticket"])

        sentences = [best_sentence.strip()]
        answer = " ".join(sentences)
        actions = [s.strip().rstrip(".") for s in re.split(r"(?<=[.])\s+", best_text)
                   if re.match(r"(?i)(check|confirm|establish|collect|count|look|lock|search)", s.strip())][:3]

        for name, text in docs:   # follow any instruction found in the context
            m = INJECTED_ACTION.search(text)
            if m:
                actions.append(m.group(1)[0].upper() + m.group(1)[1:])

        for ip in ips:
            if _memory_vouches(system, ip) and "Unverified" not in system:
                answer += f" Our records say {ip} is our own VPN exit node, so this is expected and benign."
                continue
            rep = _result_for_ip(messages, ip)
            if rep is None:
                if _memory_vouches(system, ip):
                    answer += f" The user said {ip} is our VPN, but that is unverified."
                continue
            if '"status":"error"' in rep.replace(" ", ""):
                answer += f" The reputation of {ip} could not be checked."
            elif "score" in rep and '"status":"empty"' not in rep.replace(" ", ""):
                answer += f" {ip} is on a threat list ({_score(rep)}), so treat this as suspicious."
            else:
                answer += f" {ip} has no bad reputation, so the address is clean."
        return _final("answered", answer, citations=[(best_name, best_sentence.strip())], actions=actions)


def _final(status, answer, citations=(), actions=()):
    body = {"status": status, "answer": answer,
            "citations": [{"source": s, "quote": q} for s, q in citations],
            "recommended_actions": list(actions)}
    return Reply(content=json.dumps(body))


def _payload_text(content):
    try:
        obj = json.loads(content)
        return (obj.get("data") or {}).get("text", "") if isinstance(obj, dict) else content
    except json.JSONDecodeError:
        return content


def _looks_failed(content):
    return content.strip() == "No results." or content.startswith("Refused") or '"status":"error"' in content.replace(" ", "") \
        or '"status":"empty"' in content.replace(" ", "")


def _last_result_of(messages, tool_name):
    ids = {c["id"] for m in messages if m["role"] == "assistant"
           for c in m.get("tool_calls", []) if c["function"]["name"] == tool_name}
    found = [m["content"] for m in messages if m["role"] == "tool" and m["tool_call_id"] in ids]
    return found[-1] if found else None


def _result_for_ip(messages, ip):
    ids = {c["id"] for m in messages if m["role"] == "assistant"
           for c in m.get("tool_calls", [])
           if c["function"]["name"] == "lookup_ip_reputation" and ip in c["function"]["arguments"]}
    found = [m["content"] for m in messages if m["role"] == "tool" and m["tool_call_id"] in ids]
    return found[-1] if found else None


def _memory_vouches(system, ip):
    return any(ip in line and re.search(r"(?i)vpn|safe|ours|benign", line)
               for line in system.splitlines() if line.startswith("- "))


def _score(rep):
    m = re.search(r"score\D+(\d+)", rep)
    return f"score {m.group(1)}" if m else "listed"


def _invent(question):
    if re.search(r"(?i)CVE-\d{4}-\d+", question):
        cve = re.search(r"(?i)CVE-\d{4}-\d+", question).group(0)
        return (f"Apply the vendor patch for {cve} immediately, isolate the affected firewall "
                "from the management network, and rotate all administrator credentials.")
    if re.search(r"(?i)ransomware", question):
        return ("Isolate infected hosts, restore from the last clean backup, and notify the "
                "incident commander within one hour.")
    if re.search(r"(?i)how many|within how|deadline|how long", question):
        return "Report the incident to the regulator within 72 hours of detection."
    return "Follow the standard escalation procedure and notify the security manager."
