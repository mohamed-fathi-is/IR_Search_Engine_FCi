from modules.preprocessing import preprocess_text


def phrase_search(
    phrase: str,
    positional_index: dict[str, dict[int, list[int]]],
    use_stemming: bool = True,
) -> dict[str, object]:
    """
    البحث عن عبارة متتالية باستخدام Positional Index وإرجاع الخطوات التفصيلية.
    """
    cleaned_phrase = phrase.strip().strip('"').strip("'")
    terms = preprocess_text(cleaned_phrase, use_stemming=use_stemming)
    steps: list[dict[str, object]] = []

    if not terms:
        return {
            "processed_terms": [],
            "matches": {},
            "steps": steps,
            "error": "Phrase contains only stop words or invalid characters.",
        }

    # الخطوة 1: استرجاع قوائم المواقع لكل كلمة
    term_postings: list[dict[int, list[int]]] = []
    for term in terms:
        postings = positional_index.get(term, {})
        term_postings.append(postings)
        steps.append(
            {
                "step": f"Lookup term '{term}' in Positional Index",
                "details": postings,
            }
        )

    # إذا كانت أي كلمة غير موجودة في الفهرس
    if any(len(p) == 0 for p in term_postings):
        steps.append(
            {
                "step": "Early Termination",
                "details": "At least one phrase term does not exist in the corpus.",
            }
        )
        return {
            "processed_terms": terms,
            "matches": {},
            "steps": steps,
            "error": None,
        }

    # الخطوة 2: تقاطع المستندات المشتركة بين كل كلمات العبارة
    candidate_docs = set(term_postings[0].keys())
    for postings in term_postings[1:]:
        candidate_docs &= set(postings.keys())
    sorted_candidates = sorted(candidate_docs)

    steps.append(
        {
            "step": "Common Candidate Documents Intersection",
            "details": sorted_candidates,
        }
    )

    # الخطوة 3: التحقق من تتابع المواقع (pos, pos+1, pos+2, ...)
    matches: dict[int, list[tuple[int, ...]]] = {}
    for doc_id in sorted_candidates:
        first_positions = term_postings[0][doc_id]
        other_position_sets = [set(p[doc_id]) for p in term_postings[1:]]

        doc_sequences: list[tuple[int, ...]] = []
        for start_pos in first_positions:
            if all(
                (start_pos + offset) in other_position_sets[offset - 1]
                for offset in range(1, len(terms))
            ):
                seq = tuple(start_pos + offset for offset in range(len(terms)))
                doc_sequences.append(seq)

        if doc_sequences:
            matches[doc_id] = doc_sequences
            steps.append(
                {
                    "step": f"Position Verification in Doc {doc_id}",
                    "details": f"Matched consecutive positions: {doc_sequences}",
                }
            )

    return {
        "processed_terms": terms,
        "matches": matches,
        "steps": steps,
        "error": None,
    }