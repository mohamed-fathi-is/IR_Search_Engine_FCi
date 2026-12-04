import streamlit as st
from app import get_engine_data
from modules.soundex import soundex_search

st.set_page_config(page_title="Soundex Search", page_icon="🔊", layout="wide")
st.title("🔊 Phonetic Search (Soundex Algorithm)")

use_stemming = st.session_state.get("use_stemming", True)
documents, _, _, _, soundex_index = get_engine_data(use_stemming=use_stemming)

query_word = st.text_input("Enter a word for phonetic matching:", value="Robert")

if st.button("Run Soundex Search", type="primary"):
    res = soundex_search(query_word, soundex_index)

    if res["error"]:
        st.error(res["error"])
    else:
        st.metric("Generated Soundex Code", res["code"])

        st.subheader("Step-by-Step Soundex Encoding")
        for step in res["steps"]:
            st.write(step)

        matched_terms = res["matched_terms"]
        if not matched_terms:
            st.warning(f"No terms in the corpus share the Soundex code `{res['code']}`.")
        else:
            st.success(
                f"Found {len(matched_terms)} phonetically similar term(s) with code `{res['code']}`:"
            )
            for term, doc_ids in matched_terms.items():
                with st.expander(f"Term: '{term}' — Found in {len(doc_ids)} document(s): {doc_ids}", expanded=True):
                    for doc_id in doc_ids:
                        st.write(f"- **Doc {doc_id}:** {documents[doc_id]}")