import streamlit as st
from utils.document_loader import load_documents
from modules.preprocessing import preprocess_corpus, preprocess_step_by_step
from modules.inverted_index import build_inverted_index
from modules.positional_index import build_positional_index
from modules.boolean_retrieval import execute_boolean_query
from modules.phrase_retrieval import phrase_search
from modules.soundex import build_soundex_index, soundex_search

st.set_page_config(
    page_title="IR Search Engine",
    page_icon="🔍",
    layout="wide",
)


@st.cache_data
def get_engine_data(use_stemming: bool = True):
    documents = load_documents()
    processed_docs = preprocess_corpus(documents, use_stemming=use_stemming)
    inverted_index = build_inverted_index(processed_docs)
    positional_index = build_positional_index(processed_docs)
    soundex_index = build_soundex_index(documents)
    return documents, processed_docs, inverted_index, positional_index, soundex_index


def main():
    st.title("🔍 Information Retrieval (IR) Search Engine")
    st.markdown(
       "Interactive Information Retrieval Engine — Visualizing Index Construction & Search Algorithms Step by Step."
    )

    with st.sidebar:
        st.header("⚙️ Engine Settings")
        use_stemming = st.checkbox("Enable Porter Stemming", value=True)
        st.session_state["use_stemming"] = use_stemming

    try:
        (
            documents,
            processed_docs,
            inverted_index,
            positional_index,
            soundex_index,
        ) = get_engine_data(use_stemming=use_stemming)
    except FileNotFoundError as e:
        st.error(str(e))
        st.info("تأكد من وجود ملف المستندات في المسار: `data/documents.txt`")
        return

    # إحصائيات سريعة
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Documents", len(documents))
    col2.metric("Unique Indexed Terms", len(inverted_index))
    col3.metric("Positional Entries", len(positional_index))
    col4.metric("Soundex Codes", len(soundex_index))

    st.divider()

    # واجهة موحدة مع Dropdown لاختيار النموذج وتنفيذ الاستعلام مباشرة
    st.subheader("🚀 Quick Interactive Retrieval Playground")
    model_choice = st.selectbox(
        "Select Retrieval / Processing Model:",
        [
            "Text Preprocessing Pipeline",
            "Boolean Retrieval (AND / OR / NOT)",
            "Phrase Query (Positional Index)",
            "Phonetic Search (Soundex)",
        ],
    )

    query_input = st.text_input(
        "Enter your query or sample text:",
        value="information AND retrieval",
    )

    if st.button("Execute Query", type="primary"):
        if model_choice == "Text Preprocessing Pipeline":
            steps = preprocess_step_by_step(query_input)
            st.write("**1. Case Folding:**", steps["lowercased"])
            st.write("**2. Tokenization:**", steps["tokens"])
            st.write("**3. After Stop-Word Removal:**", steps["without_stopwords"])
            st.write("**4. After Porter Stemming:**", steps["stemmed"])

        elif model_choice == "Boolean Retrieval (AND / OR / NOT)":
            res = execute_boolean_query(
                query_input, inverted_index, list(documents.keys()), use_stemming
            )
            if res["error"]:
                st.error(res["error"])
            else:
                st.success(f"Matched Document IDs ({len(res['results'])}): {res['results']}")
                with st.expander("Step-by-Step Execution Trace", expanded=True):
                    for idx, step in enumerate(res["steps"], 1):
                        st.markdown(f"**Step {idx}:** `{step['operation']}` → `{step['output']}`")
                for doc_id in res["results"][:10]:
                    st.info(f"**Doc {doc_id}:** {documents[doc_id]}")

        elif model_choice == "Phrase Query (Positional Index)":
            res = phrase_search(query_input, positional_index, use_stemming)
            if res["error"]:
                st.error(res["error"])
            else:
                st.success(f"Matched Documents ({len(res['matches'])}): {list(res['matches'].keys())}")
                with st.expander("Step-by-Step Positional Trace", expanded=True):
                    for idx, step in enumerate(res["steps"], 1):
                        st.markdown(f"**Step {idx} — {step['step']}:** `{step['details']}`")
                for doc_id, positions in list(res["matches"].items())[:10]:
                    st.info(f"**Doc {doc_id}** (Positions: `{positions}`): {documents[doc_id]}")

        elif model_choice == "Phonetic Search (Soundex)":
            res = soundex_search(query_input, soundex_index)
            if res["error"]:
                st.error(res["error"])
            else:
                st.success(f"Soundex Code for `{res['query_word']}`: **{res['code']}**")
                for s in res["steps"]:
                    st.write(s)
                st.write("**Matching Terms & Documents:**", res["matched_terms"])


if __name__ == "__main__":
    main()