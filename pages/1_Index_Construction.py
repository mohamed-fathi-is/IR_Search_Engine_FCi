import pandas as pd
import streamlit as st
from app import get_engine_data
from modules.preprocessing import STOP_WORDS, preprocess_step_by_step

st.set_page_config(page_title="Index Construction", page_icon="🏗️", layout="wide")
st.title("🏗️ Step 1 & 2: Preprocessing & Index Construction")

use_stemming = st.session_state.get("use_stemming", True)
documents, processed_docs, inverted_index, positional_index, _ = get_engine_data(
    use_stemming=use_stemming
)

tab1, tab2, tab3 = st.tabs(
    ["1. Document Preprocessing", "2. Inverted Index", "3. Positional Index"]
)

with tab1:
    st.subheader("Document Preprocessing Inspection")
    doc_ids = list(documents.keys())
    selected_doc = st.selectbox("Select Document ID:", doc_ids)
    steps = preprocess_step_by_step(documents[selected_doc])

    st.markdown("**Original Text:**")
    st.code(steps["original"])
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**Tokens (Case-Folded):**")
        st.write(steps["tokens"])
    with col2:
        st.markdown("**After Stop-Word Removal (57 Stop Words):**")
        st.write(steps["without_stopwords"])
    st.markdown("**Final Stemmed Tokens:**")
    st.success(steps["stemmed"])

    with st.expander("View Configured 57 Stop Words List"):
        st.write(sorted(STOP_WORDS))

with tab2:
    st.subheader("Inverted Index")
    term_filter = st.text_input("Filter terms (optional):", key="inv_filter").strip().lower()
    rows = [
        {"Term": term, "Doc Frequency (DF)": len(postings), "Posting List (Doc IDs)": str(postings)}
        for term, postings in inverted_index.items()
        if not term_filter or term_filter in term
    ]
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

with tab3:
    st.subheader("Positional Index")
    pos_filter = st.text_input("Filter terms (optional):", key="pos_filter").strip().lower()
    pos_rows = [
        {
            "Term": term,
            "Doc Frequency": len(doc_map),
            "Total Occurrences": sum(len(positions) for positions in doc_map.values()),
            "Postings {DocID: [Positions]}": str(doc_map),
        }
        for term, doc_map in positional_index.items()
        if not pos_filter or pos_filter in term
    ]
    st.dataframe(pd.DataFrame(pos_rows), use_container_width=True, hide_index=True)