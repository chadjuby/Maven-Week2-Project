import streamlit as st

from rag import runtime
from rag import export, feedback
from rag.config import ConfigError, load_settings
from rag.viz import subgraph_figure

TITLES = {"vector": "Vector RAG", "graph": "GraphRAG"}

st.set_page_config(page_title="Org Knowledge: GraphRAG vs. Vector RAG", layout="wide")
st.title("Org Knowledge: GraphRAG vs. Vector RAG")


def safe(text: str) -> str:
    """Stop Streamlit treating dollar amounts as LaTeX."""
    return text.replace("$", r"\$")


def render_output(name: str, out: dict) -> None:
    st.subheader(TITLES[name])
    if "error" in out:
        st.error(out["error"])
        return
    r = out["result"]
    if r["refused"]:
        st.warning(r["answer"])
        st.caption("Declined: the retrieved context did not contain the answer.")
    else:
        st.markdown(safe(r["answer"]))
        if r["citations"]:
            st.markdown("**Citations:** " + ", ".join(f"`{c}`" for c in r["citations"]))
        if r["unverified_citations"]:
            st.caption(
                "Not found in what was retrieved: "
                + ", ".join(f"`{c}`" for c in r["unverified_citations"])
            )
    st.caption(f"Time: {r['latency']:.1f} s")
    with st.expander("What was retrieved"):
        if name == "vector":
            for p in r["retrieved"]["passages"]:
                st.markdown(f"**`{p['citation']}`**")
                st.text(p["text"])
        else:
            ret = r["retrieved"]
            linked = ", ".join(ret["linked_entities"]) or "none"
            st.markdown(f"**Linked entities** ({ret['link_method']}): {linked}")
            if ret["context"]:
                st.code(ret["context"], language=None)


# ---------- configuration and systems ----------
try:
    settings = load_settings()
except ConfigError as exc:
    st.error(str(exc))
    st.stop()

# A failed load is not remembered: every rerun tries again until it works, so fixing the
# index outside the app (for example with rag.ingest) and pressing Rerun is enough.
if "systems_loaded" not in st.session_state or st.session_state.get("systems") is None:
    try:
        st.session_state["systems"] = runtime.build_systems(settings)
        st.session_state["systems_error"] = None
        st.session_state["systems_loaded"] = True
    except Exception as exc:
        st.session_state["systems"] = None
        st.session_state["systems_error"] = runtime.readable_error(exc)
systems = st.session_state["systems"]

# ---------- sidebar ----------
with st.sidebar:
    st.header("Index")
    if systems:
        c = systems.counts
        st.write(f"**Documents:** {c['documents']}  \n**Chunks:** {c['chunks']}")
        st.write(f"**Graph nodes:** {c['nodes']}  \n**Graph edges:** {c['edges']}")
    else:
        st.write("No index loaded.")
    st.header("Models")
    st.write(f"**Chat:** {settings.llm_model}  \n**Embeddings:** {settings.embed_model}")
    if st.button("Rebuild index and graph"):
        with st.spinner("Rebuilding (embedding the documents)..."):
            try:
                runtime.rebuild_index(settings)
            except Exception as exc:
                st.error(runtime.readable_error(exc))
            else:
                for key in ("systems_loaded", "last"):
                    st.session_state.pop(key, None)
                st.rerun()

# ---------- question ----------
if st.session_state.get("systems_error"):
    st.error(st.session_state["systems_error"])
    st.info("Use **Rebuild index and graph** in the sidebar if the index is missing or out of date.")

mode = st.radio("Answer with", list(runtime.MODES), index=2, horizontal=True)
with st.form("ask"):
    question = st.text_input("Question", placeholder="Who approved the decision to use PostgreSQL?")
    asked = st.form_submit_button("Ask", disabled=systems is None)

if asked and question.strip():
    with st.spinner("Thinking..."):
        outputs = runtime.run_systems(systems, question.strip(), mode)
    st.session_state["last"] = {"question": question.strip(), "mode": mode, "outputs": outputs}

last = st.session_state.get("last")
answers_tab, graph_tab = st.tabs(["Answers", "Graph"])

with answers_tab:
    if last:
        st.caption(f"Question: {last['question']}")
        cols = st.columns(len(last["outputs"]))
        for col, (name, out) in zip(cols, last["outputs"].items()):
            with col:
                render_output(name, out)
        with st.expander("Rate these answers"):
            for name in last["outputs"]:
                rating = st.slider(f"{name} answer", 0, 5, 3, key=f"rate_{name}")
                if st.button(f"Save {name} rating", key=f"save_{name}"):
                    feedback.record(last["question"], name, rating)
                    st.success("Thanks, rating saved.")
    else:
        st.write("Ask a question to see the answers.")

with graph_tab:
    graph_out = last["outputs"].get("graph") if last else None
    if graph_out is None:
        st.info("Run a question in Graph or Both mode to see the subgraph used for the answer.")
    elif "error" in graph_out:
        st.info("The graph system failed, so there is no subgraph to draw.")
    elif graph_out["result"]["refused"] and not graph_out["result"]["retrieved"]["linked_ids"]:
        st.info("No entities were linked to the question, so no subgraph was used.")
    else:
        ret = graph_out["result"]["retrieved"]
        st.caption(
            f"{ret['subgraph'].number_of_nodes()} nodes, {ret['subgraph'].number_of_edges()} edges. "
            "Larger circles with a dark outline are the entities linked to the question."
        )
        st.plotly_chart(subgraph_figure(ret["subgraph"], ret["linked_ids"]), width="stretch")

# ---------- export and import ----------
with st.sidebar:
    st.subheader("History")
    export_name = st.text_input("Export file name", value="history.md")
    if st.button("Export history"):
        path = export.export_history(st.session_state.get("history", []), export_name)
        st.success(f"Exported to {path}")
    uploaded = st.file_uploader("Import a saved session", type=["pkl"])
    if uploaded is not None:
        st.session_state["history"] = export.import_session(uploaded.read())
        st.success(f"Imported {len(st.session_state['history'])} questions.")
