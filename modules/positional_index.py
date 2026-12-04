def build_positional_index(
    processed_documents: dict[int, list[str]]
) -> dict[str, dict[int, list[int]]]:

    positional_index: dict[str, dict[int, list[int]]] = {}

    for doc_id in sorted(processed_documents.keys()):
        tokens = processed_documents[doc_id]
        for position, word in enumerate(tokens):
            if word not in positional_index:
                positional_index[word] = {}
            if doc_id not in positional_index[word]:
                positional_index[word][doc_id] = []
            positional_index[word][doc_id].append(position)

    return {
        word: dict(sorted(positional_index[word].items()))
        for word in sorted(positional_index.keys())
    }