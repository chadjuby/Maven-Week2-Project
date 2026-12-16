import streamlit as st

from rag.config import ConfigError, load_settings

st.set_page_config(page_title="Org Knowledge: GraphRAG vs. Vector RAG", layout="wide")

st.title("Org Knowledge: GraphRAG vs. Vector RAG")
st.info(
    "Placeholder page. The question box, Vector/Graph/Both toggle and Graph tab "
    "arrive in milestone 5."
)

with st.sidebar:
    st.header("Configuration")
    try:
        settings = load_settings()
    except ConfigError as exc:
        st.error(str(exc))
    else:
        st.write(f"**Chat model:** {settings.llm_model}")
        st.write(f"**Chat endpoint:** {settings.llm_base_url}")
        st.write(f"**Embedding model:** {settings.embed_model}")
        st.write(f"**Embedding endpoint:** {settings.embed_base_url}")
        st.write(f"**API key:** {settings.masked_api_key}")
