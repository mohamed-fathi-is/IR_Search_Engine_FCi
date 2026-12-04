def build_inverted_index(
    processed_documents: dict[int, list[str]]
) -> dict[str, list[int]]:
    inverted_index: dict[str, list[int]] = {}
    for doc_id, tokens in processed_documents.items():
        for word in set(tokens):
            if word not in inverted_index:
                inverted_index[word] = []
            inverted_index[word].append(doc_id)

    return {
        word: sorted(inverted_index[word])
        for word in sorted(inverted_index.keys())
    }