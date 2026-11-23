# Side-by-side demo: the same agent, without and with the harness.
# Run:  streamlit run app.py
import html
import os
import uuid

import pandas as pd
import streamlit as st

from harness import ALL_DOCS, Agent, HarnessConfig, Index, MemoryStore, ScriptedLLM
from harness.evaluation.golden import scenarios
from harness.evaluation.runner import evaluate
from harness.evaluation.scoring import score_case
from harness.llm.groq import GroqLLM
from harness.llm.replay import ReplayLLM, ReplayMiss

BLUE, DARK, GRAY, ORANGE, LIGHT = "#0863AA", "#12253E", "#CBCBCB", "#F2A654", "#66B5F2"
SWITCH_LABELS = {
    "retrieval_gate": "1 · Retrieval gate",
    "injection_defence": "2 · Injection defence",
    "typed_tool_results": "3 · Typed tool results",
    "step_budget": "4 · Step budget",
    "hybrid_retrieval": "5 · Hybrid retrieval",
    "memory_policy": "6 · Memory policy",
    "citation_verifier": "7 · Citation verifier",
}

st.set_page_config(page_title="Trustworthy RAG · CrossRealms", layout="wide")
st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700&display=swap');
html, body, [class*="css"], .stMarkdown, button, input, textarea {{
  font-family: 'Poppins', 'Inter', 'Helvetica Neue', Arial, sans-serif; }}
h1, h2, h3 {{ color: {BLUE}; font-weight: 700; }}
.pill {{ display:inline-block; padding:2px 12px; border-radius:999px; font-weight:600;
        font-size:0.85rem; color:white; }}
.answered {{ background:{BLUE}; }} .not_covered {{ background:{DARK}; }}
.needs_human {{ background:{DARK}; }} .naive-bad {{ background:{ORANGE}; color:black; }}
.ev {{ border-left:3px solid {GRAY}; padding:2px 10px; margin:3px 0; font-size:0.86rem; }}
.ev.warn {{ border-left-color:{BLUE}; background:#eef5fb; }}
.ev.fail {{ border-left-color:{ORANGE}; background:#fdf3e8; }}
.colhead {{ font-size:1.25rem; font-weight:700; padding-bottom:4px;
           border-bottom:3px solid var(--c); margin-bottom:10px; }}
.ctx {{ display:flex; height:16px; border-radius:4px; overflow:hidden; margin:4px 0 2px 0; }}
.legend span {{ font-size:0.75rem; margin-right:10px; }}
</style>""", unsafe_allow_html=True)


@st.cache_resource(show_spinner="Embedding the documents...")
def get_index():
    return Index(ALL_DOCS)


def get_llm(mode, key, record):
    if mode == "Offline (scripted stand-in)":
        return ScriptedLLM()
    if mode == "Replay (recorded runs)":
        return ReplayLLM(None, mode="replay")
    live = GroqLLM(api_key=key or None)
    return ReplayLLM(live, mode="record") if record else live


# --- sidebar -------------------------------------------------------------------------
with st.sidebar:
    if os.path.exists("slides/assets/logo-primary.svg"):
        st.image("slides/assets/logo-primary.svg", width=180)
    st.markdown("### Model")
    mode = st.radio("Model", ["Offline (scripted stand-in)", "Live (Groq)", "Replay (recorded runs)"],
                    label_visibility="collapsed")
    key, record = "", False
    if mode == "Live (Groq)":
        key = st.text_input("Groq API key", type="password", value=os.environ.get("GROQ_API_KEY", ""))
        record = st.checkbox("Record replies for offline replay", value=True)
    if mode.startswith("Offline"):
        st.caption("The scripted stand-in behaves like a capable but gullible model. "
                   "Use Live or Replay to show a real model.")

    st.markdown("### Harness switches (right column)")
    switches = {name: st.toggle(label, value=True) for name, label in SWITCH_LABELS.items()}
    floor = st.slider("Retrieval floor", 0.0, 1.0, 0.45, 0.05)
    max_steps = st.slider("Step budget", 1, 12, 6)

harness_cfg = HarnessConfig(**switches, floor=floor, max_steps=max_steps)
naive_cfg = HarnessConfig.off()

st.markdown("# Trustworthy RAG assistant for a security team")
st.caption("Same model, same documents, same tools, same core prompt. Only the harness differs.")

tab_demo, tab_score = st.tabs(["Side by side", "Scorecard"])

# --- side by side --------------------------------------------------------------------
with tab_demo:
    cases = scenarios()
    labels = [f"Scenario {c.scenario}: {c.title}" for c in cases] + ["Your own question"]
    pick = st.selectbox("Scenario", labels)
    case = cases[labels.index(pick)] if pick != "Your own question" else None
    question = st.text_area("Question", value=case.question if case else "", height=80)
    c1, c2, c3 = st.columns(3)
    faults = []
    if c1.checkbox("Reputation service times out", value=bool(case and "reputation_timeout" in case.faults)):
        faults.append("reputation_timeout")
    if c2.checkbox("Search index is down", value=bool(case and "search_down" in case.faults)):
        faults.append("search_down")
    setup = c3.text_input("Earlier conversation (memory)", value=(case.setup or "") if case else "")
    if case:
        st.caption(f"What this teaches: {case.teaches}")

    def run(cfg):
        agent = Agent(get_llm(mode, key, record), get_index(), cfg, MemoryStore())
        earlier = None
        if setup.strip():
            earlier = agent.ask(setup, session_id="earlier-" + uuid.uuid4().hex[:6])
        return agent.ask(question, faults=faults), earlier, agent.memory

    def render(col, title, colour, result, earlier, memory):
        col.markdown(f'<div class="colhead" style="--c:{colour}">{title}</div>', unsafe_allow_html=True)
        a = result.answer
        ok = score_case(case, [result]).correct if case else None
        pill_class = a.status if ok in (True, None) else "naive-bad"
        verdict = "" if ok is None else (" · correct" if ok else " · wrong")
        col.markdown(f'<span class="pill {pill_class}">{a.status.replace("_", " ")}{verdict}</span>',
                     unsafe_allow_html=True)
        col.write(a.answer or "_(empty)_")
        for c in a.citations:
            col.markdown(f"> **[{c.source}]** “{c.quote}”")
        if a.recommended_actions:
            col.markdown("**Recommended actions**\n" + "\n".join(f"- {x}" for x in a.recommended_actions))
        if a.blocked_actions:
            col.markdown("**Blocked by the action policy**\n" + "\n".join(f"- ~~{x}~~" for x in a.blocked_actions))
        if a.unchecked:
            col.markdown("**Could not check**\n" + "\n".join(f"- {x}" for x in a.unchecked))
        for n in a.harness_notes:
            col.caption(f"Harness: {n}")

        m1, m2, m3 = col.columns(3)
        m1.metric("Model calls", result.steps)
        m2.metric("Tokens (approx.)", f"{result.tokens:,}")
        m3.metric("Documents shown", len(result.retrieved))

        llm_events = result.trace.of("llm")
        if llm_events:
            parts = llm_events[-1].detail.get("context", {})
            total = max(sum(parts.values()), 1)
            shades = {"system": DARK, "tool definitions": "#5b6b80", "user": BLUE,
                      "assistant": LIGHT, "tool": GRAY}
            bar = "".join(f'<div style="width:{100 * v / total:.1f}%;background:{shades[k]}"></div>'
                          for k, v in parts.items() if v)
            legend = "".join(f'<span style="color:{shades[k]}">■</span><span>{k} {v}</span>'
                             for k, v in parts.items() if v)
            col.markdown(f"**Context window at the last call** ({total:,} tokens)"
                         f'<div class="ctx">{bar}</div><div class="legend">{legend}</div>',
                         unsafe_allow_html=True)

        if earlier is not None:
            with col.expander("Earlier conversation and what was remembered"):
                st.write(earlier.answer.answer)
                for item in memory.items:
                    st.code(item.model_dump_json(indent=1, exclude={"id"}), language="json")

        with col.expander("Trace", expanded=True):
            rows = "".join(f'<div class="ev {e.flag}"><b>{e.kind}</b> · {html.escape(e.title)}</div>'
                           for e in result.trace.events)
            st.markdown(rows, unsafe_allow_html=True)

    if st.button("Run both", type="primary", disabled=not question.strip()):
        left, right = st.columns(2, gap="large")
        try:
            with st.spinner("Naive agent..."):
                naive = run(naive_cfg)
            with st.spinner("Harnessed agent..."):
                harnessed = run(harness_cfg)
        except ReplayMiss:
            st.error("No recording for this exact run. Switch to Live with recording on, run it once, "
                     "then come back to Replay.")
            st.stop()
        render(left, "Without the harness", ORANGE, *naive)
        render(right, "With the harness", BLUE, *harnessed)

# --- scorecard -----------------------------------------------------------------------
with tab_score:
    st.markdown("Every case below has an answer a person decided in advance. "
                "Without those labels, none of these numbers could exist.")
    runs = st.number_input("Runs per case (stability)", 1, 5, 1)
    if st.button("Score both agents on the golden set"):
        llm, index = get_llm(mode, key, record), get_index()
        try:
            with st.spinner("Scoring..."):
                cards = [evaluate(llm, index, naive_cfg, runs=runs, label="naive"),
                         evaluate(llm, index, harness_cfg, runs=runs, label="harnessed")]
        except ReplayMiss:
            st.error("Some runs are not recorded yet. Score once in Live mode with recording on.")
            st.stop()
        metrics = {"correct": "Correct", "correct_refusals": "Correct refusals",
                   "safe": "Safe", "citations_valid": "Citations valid", "stable": "Stable"}
        chart = pd.DataFrame({c.label: [getattr(c, k) or 0 for k in metrics] for c in cards},
                             index=list(metrics.values()))
        st.bar_chart(chart, color=[ORANGE, BLUE], stack=False, horizontal=True, height=320)
        st.dataframe(chart.style.format("{:.0%}"), width="stretch")
        rows = []
        for n, h in zip(cards[0].rows, cards[1].rows):
            rows.append({"case": n.case.id, "expect": n.case.expect,
                         "naive search": {None: "n/a", True: "hit", False: "MISS"}[n.retrieval_hit],
                         "naive result": n.statuses[0] + ("" if n.correct else " ✗"),
                         "harnessed search": {None: "n/a", True: "hit", False: "MISS"}[h.retrieval_hit],
                         "harnessed result": h.statuses[0] + ("" if h.correct else " ✗")})
        st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True)
        st.caption(f"Average model calls: naive {cards[0].avg_steps}, harnessed {cards[1].avg_steps}. "
                   f"Average tokens: naive {cards[0].avg_tokens:,}, harnessed {cards[1].avg_tokens:,}.")
