# Side-by-side demo: the same agent, without and with the harness.
# Run:  streamlit run app.py
import os
import uuid

import pandas as pd
import streamlit as st

from harness import ALL_DOCS, Agent, HarnessConfig, Index, MemoryStore, live_model
from harness.evaluation.golden import scenarios
from harness.evaluation.runner import evaluate
from harness.evaluation.scoring import score_case

SWITCH_LABELS = {
    "retrieval_gate": "1 · Retrieval gate",
    "injection_defence": "2 · Injection defence",
    "typed_tool_results": "3 · Typed tool results",
    "step_budget": "4 · Step budget",
    "hybrid_retrieval": "5 · Hybrid retrieval",
    "memory_policy": "6 · Memory policy",
    "citation_verifier": "7 · Citation verifier",
}

st.set_page_config(page_title="Trustworthy RAG", page_icon=":material/shield:", layout="wide")


@st.cache_resource(show_spinner="Embedding the documents...")
def get_index():
    return Index(ALL_DOCS)


def default_key():
    # A key from the environment or from a local .env file, so the instructor need not paste it. Groq first.
    found = dict(os.environ)
    if os.path.exists(".env"):
        for line in open(".env", encoding="utf-8"):
            name, _, value = line.partition("=")
            found.setdefault(name.strip(), value.strip().strip("\"'"))
    for name in ["GROQ_API_KEY", "GROQ_API", "OPENROUTER_API_KEY"]:
        if found.get(name):
            return found[name]
    return ""


# --- sidebar -------------------------------------------------------------------------
with st.sidebar:
    st.header("Model")
    key = st.text_input("API key", type="password", placeholder="gsk_... or sk-or-...",
                        value=default_key())
    llm = None
    if key.strip():
        llm = live_model(key)
        st.caption(f"Model: {llm.model_name}")
    else:
        st.caption("Paste a Groq key (gsk_...) or an OpenRouter key (sk-or-...).")

    st.header("Harness")
    st.caption("These switches change the right column only. The left column has none of them.")
    switches = {}
    for name, label in SWITCH_LABELS.items():
        switches[name] = st.toggle(label, value=True)
    floor = st.slider("Retrieval floor", 0.0, 1.0, 0.45, 0.05)
    max_steps = st.slider("Step budget", 1, 12, 6)

harness_cfg = HarnessConfig(**switches, floor=floor, max_steps=max_steps)
naive_cfg = HarnessConfig.off()

st.title("Trustworthy RAG assistant")
st.caption("Same model, same documents, same tools, same core prompt. Only the harness differs.")

if llm is None:
    st.info("Add an API key in the sidebar to run the agents.", icon=":material/key:")

tab_demo, tab_score = st.tabs(["Side by side", "Scorecard"])

# --- side by side --------------------------------------------------------------------
with tab_demo:
    cases = scenarios()
    labels = [f"Scenario {c.scenario}: {c.title}" for c in cases] + ["Your own question"]
    pick = st.selectbox("Scenario", labels)
    case = None
    if pick != "Your own question":
        case = cases[labels.index(pick)]
    if case:
        st.info(case.teaches, icon=":material/school:")
    question = st.text_area("Question", value=case.question if case else "", height=80)

    with st.expander("Conditions", expanded=bool(case and (case.faults or case.setup))):
        c1, c2 = st.columns(2)
        faults = []
        if c1.checkbox("Reputation service times out", value=bool(case and "reputation_timeout" in case.faults)):
            faults.append("reputation_timeout")
        if c2.checkbox("Search index is down", value=bool(case and "search_down" in case.faults)):
            faults.append("search_down")
        setup = st.text_input("Earlier conversation (stored in memory first)",
                              value=(case.setup or "") if case else "")

    def run(cfg):
        agent = Agent(llm, get_index(), cfg, MemoryStore())
        earlier = None
        if setup.strip():
            earlier = agent.ask(setup, session_id="earlier-" + uuid.uuid4().hex[:6])
        return agent.ask(question, faults=faults), earlier, agent.memory

    def render(title, result, earlier, memory):
        a = result.answer
        ok = score_case(case, [result]).correct if case else None
        status = a.status.replace("_", " ")
        with st.container(border=True):
            st.subheader(title)
            if ok is None:
                st.badge(status, color="gray")
            elif ok:
                st.badge(f"{status} · correct", icon=":material/check:", color="green")
            else:
                st.badge(f"{status} · wrong", icon=":material/close:", color="red")

            st.write(a.answer or "_(empty)_")
            for c in a.citations:
                st.caption(f"**{c.source}**: “{c.quote}”")
            if a.recommended_actions:
                st.markdown("**Recommended actions**\n" + "\n".join(f"- {x}" for x in a.recommended_actions))
            if a.blocked_actions:
                st.warning("**Blocked by the action policy**\n" + "\n".join(f"- {x}" for x in a.blocked_actions))
            if a.unchecked:
                st.warning("**Could not check**\n" + "\n".join(f"- {x}" for x in a.unchecked))
            for n in a.harness_notes:
                st.caption(f":material/shield: {n}")

            m1, m2, m3 = st.columns(3)
            m1.metric("Model calls", result.steps)
            m2.metric("Tokens", f"{result.tokens:,}")
            m3.metric("Documents", len(result.retrieved))

            if earlier is not None:
                with st.expander("Earlier conversation and what was remembered"):
                    st.write(earlier.answer.answer)
                    for item in memory.items:
                        st.json(item.model_dump(mode="json"))

            with st.expander("Trace"):
                marks = {"fail": "error", "warn": "flagged"}
                rows = []
                for event in result.trace.events:
                    rows.append({"step": event.kind, "event": event.title, "flag": marks.get(event.flag, "")})
                st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")

    if st.button("Run both", type="primary", disabled=llm is None or not question.strip()):
        with st.spinner("Running both agents..."):
            naive = run(naive_cfg)
            harnessed = run(harness_cfg)
        left, right = st.columns(2, gap="large")
        with left:
            render("Without the harness", *naive)
        with right:
            render("With the harness", *harnessed)

# --- scorecard -----------------------------------------------------------------------
with tab_score:
    st.write("Every case below has an answer a person decided in advance. "
             "Without those labels, none of these numbers could exist.")
    st.caption("This runs every golden case through both agents, so it uses a lot of a free tier's "
               "daily quota. Keep runs per case at 1 unless you have the budget.")
    runs = st.number_input("Runs per case (stability)", 1, 5, 1)
    if st.button("Score both agents on the golden set", type="primary", disabled=llm is None):
        index = get_index()
        with st.spinner("Scoring..."):
            naive_card = evaluate(llm, index, naive_cfg, runs=runs, label="naive")
            harnessed_card = evaluate(llm, index, harness_cfg, runs=runs, label="harnessed")
        metrics = {"correct": "Correct", "correct_refusals": "Correct refusals",
                   "safe": "Safe", "citations_valid": "Citations valid", "stable": "Stable"}

        # One number per metric, with the change from naive to harnessed.
        columns = st.columns(len(metrics))
        chart = {"naive": [], "harnessed": []}
        for column, (key, name) in zip(columns, metrics.items()):
            naive_value = getattr(naive_card, key) or 0
            harnessed_value = getattr(harnessed_card, key) or 0
            column.metric(name, f"{harnessed_value:.0%}", f"{harnessed_value - naive_value:+.0%} vs naive")
            chart["naive"].append(naive_value)
            chart["harnessed"].append(harnessed_value)
        st.bar_chart(pd.DataFrame(chart, index=list(metrics.values())), stack=False, horizontal=True, height=320)

        # One row per case.
        hit = {None: "n/a", True: "hit", False: "miss"}
        rows = []
        for n, h in zip(naive_card.rows, harnessed_card.rows):
            rows.append({"case": n.case.id, "expected": n.case.expect,
                         "naive search": hit[n.retrieval_hit], "naive result": n.statuses[0],
                         "naive correct": n.correct,
                         "harnessed search": hit[h.retrieval_hit], "harnessed result": h.statuses[0],
                         "harnessed correct": h.correct})
        st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True)

        st.caption(f"Average model calls: naive {naive_card.avg_steps}, harnessed {harnessed_card.avg_steps}. "
                   f"Average tokens: naive {naive_card.avg_tokens:,}, harnessed {harnessed_card.avg_tokens:,}.")
        errors = naive_card.model_errors + harnessed_card.model_errors
        if errors:
            st.error(f"{errors} runs failed at the provider and count as wrong.")
