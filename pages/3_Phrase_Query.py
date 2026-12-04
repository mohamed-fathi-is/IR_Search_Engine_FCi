import streamlit as st
from app import get_engine_data
from modules.phrase_retrieval import phrase_search

st.set_page_config(page_title="Phrase Query", page_icon="💬", layout="wide")
st.title("💬 Exact Phrase Retrieval (Positional Index)")

use_stemming = st.session_state.get("use_stemming", True)
documents, _, _, positional_index, _ = get_engine_data(use_stemming=use_stemming)

phrase = st.text_input("Enter Phrase Query:", value="information retrieval")

if st.button("Search Phrase", type="primary"):
    res = phrase_search(phrase, positional_index, use_stemming=use_stemming)

    if res["error"]:
        st.error(res["error"])
    else:
        st.write("**Processed Query Terms:**", res["processed_terms"])
        matches = res["matches"]
        st.success(f"Found exact phrase in {len(matches)} document(s): {list(matches.keys())}")

        st.subheader("Step-by-Step Positional Evaluation")
        for idx, step in enumerate(res["steps"], 1):
            with st.container(border=True):
                st.markdown(f"**Step {idx}: {step['step']}**")
                st.write(step["details"])

        st.subheader("Matching Documents & Word Positions")
        for doc_id, positions in matches.items():
            st.info(
                f"**Document {doc_id}** | Token Positions: `{positions}`\n\n{documents[doc_id]}"
            )