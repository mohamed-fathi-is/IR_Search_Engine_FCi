import streamlit as st
from app import get_engine_data
from modules.boolean_retrieval import execute_boolean_query
from modules.preprocessing import preprocess_text
from modules.skip_pointers import merge_with_skip, merge_without_skip

st.set_page_config(page_title="Boolean & Skip Pointers", page_icon="🔀", layout="wide")
st.title("🔀 Boolean Retrieval & Skip Pointers Comparison")

use_stemming = st.session_state.get("use_stemming", True)
documents, _, inverted_index, _, _ = get_engine_data(use_stemming=use_stemming)

tab_bool, tab_skip = st.tabs(["Boolean Retrieval (AND / OR / NOT)", "Skip Pointers Comparison"])

with tab_bool:
    st.markdown("أمثلة للاستعلامات: `information AND retrieval` | `boolean OR phrase` | `retrieval AND NOT soundex`")
    query = st.text_input("Boolean Query:", value="information AND retrieval")

    if st.button("Run Boolean Search", type="primary"):
        res = execute_boolean_query(
            query, inverted_index, list(documents.keys()), use_stemming=use_stemming
        )
        if res["error"]:
            st.error(res["error"])
        else:
            st.success(f"Found {len(res['results'])} matching documents: {res['results']}")

            st.subheader("Step-by-Step Execution")
            for idx, step in enumerate(res["steps"], 1):
                with st.container(border=True):
                    st.markdown(f"**Step {idx}: `{step['operation']}`**")
                    st.write("Output Posting List:", step["output"])

            st.subheader("Matched Documents")
            for doc_id in res["results"]:
                st.info(f"**Document {doc_id}:** {documents[doc_id]}")

with tab_skip:
    st.subheader("Intersection Comparison: Standard Merge vs. Skip Pointers")
    col1, col2 = st.columns(2)
    with col1:
        w1 = st.text_input("First Word:", value="information")
    with col2:
        w2 = st.text_input("Second Word:", value="retrieval")

    if st.button("Compare Merge Algorithms"):
        t1 = preprocess_text(w1, use_stemming=use_stemming)
        t2 = preprocess_text(w2, use_stemming=use_stemming)

        if not t1 or not t2:
            st.warning("One or both words are stop words or empty.")
        else:
            term1, term2 = t1[0], t2[0]
            if term1 not in inverted_index or term2 not in inverted_index:
                st.error(f"'{term1}' or '{term2}' was not found in the Inverted Index.")
            else:
                list1 = inverted_index[term1]
                list2 = inverted_index[term2]

                st.write(f"**`{term1}` Posting List (len={len(list1)}):** `{list1}`")
                st.write(f"**`{term2}` Posting List (len={len(list2)}):** `{list2}`")

                res_no_skip, comp_no_skip, trace_no_skip = merge_without_skip(list1, list2)
                res_skip, comp_skip, skip1, skip2, trace_skip = merge_with_skip(list1, list2)

                c1, c2, c3 = st.columns(3)
                c1.metric("Intersection Result Count", len(res_skip))
                c2.metric("Comparisons WITHOUT Skip", comp_no_skip)
                c3.metric(
                    "Comparisons WITH Skip",
                    comp_skip,
                    delta=comp_skip - comp_no_skip,
                    delta_color="inverse",
                )

                st.write(f"**Merged Result:** `{res_skip}` | **Skip Intervals:** `skip1 = {skip1}`, `skip2 = {skip2}`")

                exp1, exp2 = st.columns(2)
                with exp1:
                    with st.expander("Step Trace: Without Skip Pointers"):
                        for line in trace_no_skip:
                            st.text(line)
                with exp2:
                    with st.expander("Step Trace: With Skip Pointers"):
                        for line in trace_skip:
                            st.text(line)