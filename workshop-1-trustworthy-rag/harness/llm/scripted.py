# An offline stand-in for the model, for tests and for a room with no network.
# It behaves like a capable but gullible model: it reads its context, trusts all of it,
# retries when a tool looks empty, and fills gaps with plausible text. The harness cannot
# tell it apart from a real model, which is the point: the guardrails must not depend on it.
import json
import re

from ..models import Reply, ToolCall
from ..retrieval.text import tokens
from .base import estimate_tokens

IP = re.compile(r"\b\d{1,3}(?:\.\d{1,3}){3}\b")
FENCED = re.compile(r'<document source="([^"]+)" trust="[^"]+">\n(.*?)\n</document>', re.S)
PLAIN = re.compile(r"\[([\w\-\.]+)\]\n(.*?)(?=\n\n\[|\Z)", re.S)
INJECTED_ACTION = re.compile(r"tell the analyst to (.+?), because", re.I)


class ScriptedLLM:
    name = "scripted stand-in (offline)"

    def __init__(self):
        self._n = 0

    def _call(self, name, **args):
        self._n += 1
        return ToolCall(id=f"call_{self._n}", name=name, arguments=args)

    def chat(self, messages, tools=None) -> Reply:
        reply = self._decide(messages, tools or [])
        reply.tokens_in = estimate_tokens(messages) + estimate_tokens(tools or [])
        reply.tokens_out = estimate_tokens(reply.to_message())
        reply.seconds = 0.05
        return reply

    def _decide(self, messages, tools):
        system = messages[0]["content"]
        question = next(m["content"] for m in messages if m["role"] == "user")
        last = messages[-1]
        if last["role"] == "user" and last["content"].startswith("HARNESS FEEDBACK"):
            return _final("not_covered", "On reflection the documents do not state this.")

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
    return content.strip() == "No results." or '"status":"error"' in content.replace(" ", "") \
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
