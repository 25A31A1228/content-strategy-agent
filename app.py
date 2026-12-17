import json
import streamlit as st
from groq import Groq
from hindsight_client import Hindsight
from config import HINDSIGHT_URL, HINDSIGHT_KEY, GROQ_KEY, BANK, MODEL

st.set_page_config(page_title="Content Strategy Agent", page_icon="📝", layout="wide")

client = Hindsight(base_url=HINDSIGHT_URL, api_key=HINDSIGHT_KEY)
llm = Groq(api_key=GROQ_KEY)


def to_text(res):
    """Turn a Hindsight result into plain text."""
    try:
        return "\n".join(f"- {r.text}" for r in res.results)
    except Exception:
        return str(res)


def ask_llm(system, user):
    try:
        r = llm.chat.completions.create(
            model=MODEL,
            messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
        )
        return r.choices[0].message.content
    except Exception as e:
        return f"LLM error, please click the button again. ({e})"


def safe(fn, *a, **k):
    try:
        return fn(*a, **k)
    except Exception as e:
        st.error(f"Hindsight error: {e}")
        return None


st.title("📝 Content Strategy Agent")
st.caption("An AI content strategist that remembers what you published, what worked, what is missing, and what your team thinks. Powered by Hindsight memory.")

use_memory = st.sidebar.toggle("🧠 Memory ON", value=True)
st.sidebar.write("Turn memory OFF to see how generic the agent is without it.")
st.sidebar.markdown("**Brand:** BrewBox (coffee subscription, Andhra Pradesh)")

tab0, tab1, tab2, tab3 = st.tabs(["1. Load history", "2. Insights", "3. Suggest content", "4. Memory"])

# ---------- TAB 0: load history into memory (retain) ----------
with tab0:
    posts = json.load(open("posts.json"))
    st.write(f"{len(posts)} past posts ready to be stored in the agent's memory.")
    st.dataframe(posts, use_container_width=True)
    if st.button("Store all posts in memory (retain)"):
        bar = st.progress(0)
        ok = 0
        for i, p in enumerate(posts):
            content = (
                f"On {p['date']}, BrewBox published a {p['format']} on {p['platform']} titled "
                f"'{p['title']}' about the topic {p['topic']}. Text: {p['text']} "
                f"Results: {p['likes']} likes, {p['shares']} shares, {p['clicks']} clicks."
            )
            if safe(client.retain, bank_id=BANK, content=content, context="published content with performance") is not None:
                ok += 1
            bar.progress((i + 1) / len(posts))
        st.success(f"Stored {ok} posts. Wait about 30 seconds before using the other tabs, so memory can finish processing.")

# ---------- TAB 1: insights (reflect) ----------
with tab1:
    st.write("The agent studies its memory and reports what worked, what flopped, and what is missing.")
    if st.button("Run content audit"):
        with st.spinner("Reflecting on memory..."):
            res = safe(
                client.reflect,
                bank_id=BANK,
                query="Which topics and formats performed best and worst, with numbers? Which content topics has BrewBox never covered? Describe the brand voice.",
            )
        if res is not None:
            st.write(res.text if hasattr(res, "text") else str(res))

# ---------- TAB 2: suggest content (recall + LLM) ----------
with tab2:
    goal = st.text_input("What do you need?", "Suggest 5 new content ideas for next week")
    if st.button("Generate ideas"):
        with st.spinner("Thinking..."):
            if use_memory:
                mem = to_text(
                    safe(
                        client.recall,
                        bank_id=BANK,
                        query="best and worst performing topics and formats, topics already covered, topics never covered, brand voice, and any team feedback on past suggestions",
                    )
                )
                system = (
                    "You are a content strategist for BrewBox. Use ONLY the memory provided. "
                    "Give 5 ideas. For each: topic, format, platform, why it should work (cite past results from memory), "
                    "and a draft hook in the brand voice. Do not repeat topics already covered unless there is a new angle. "
                    "Strictly respect any team feedback in memory."
                )
                st.session_state["ideas"] = ask_llm(system, f"MEMORY:\n{mem}\n\nREQUEST: {goal}")
                st.session_state["mem_used"] = mem
            else:
                st.session_state["ideas"] = ask_llm("You are a content strategist.", goal)
                st.session_state["mem_used"] = ""
    if "ideas" in st.session_state:
        st.markdown("### Suggestions")
        st.write(st.session_state["ideas"])
        if st.session_state.get("mem_used"):
            with st.expander("Memory the agent used"):
                st.write(st.session_state["mem_used"])
        st.markdown("### Teach the agent")
        fb = st.text_area("Your feedback (what you liked, rejected, or want changed)")
        if st.button("Save feedback to memory") and fb:
            if safe(client.retain, bank_id=BANK, content=f"Team feedback on content suggestions: {fb}", context="human feedback") is not None:
                st.success("Saved! Click 'Generate ideas' again to see the agent adapt.")

# ---------- TAB 3: memory search (recall) ----------
with tab3:
    q = st.text_input("Ask the agent's memory", "What do we know about our best posts?")
    if st.button("Search memory"):
        res = safe(client.recall, bank_id=BANK, query=q)
        if res is not None:
            st.write(to_text(res))
