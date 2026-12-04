import re
from modules.preprocessing import extract_raw_alpha_tokens

SOUNDEX_MAP: dict[str, str] = {
    "B": "1", "F": "1", "P": "1", "V": "1",
    "C": "2", "G": "2", "J": "2", "K": "2", "Q": "2", "S": "2", "X": "2", "Z": "2",
    "D": "3", "T": "3",
    "L": "4",
    "M": "5", "N": "5",
    "R": "6",
}


def generate_soundex(word: str) -> tuple[str, list[str]]:
    """
    توليد كود Soundex المكون من 4 خانات + شرح خطوات التشفير.
    """
    cleaned = re.sub(r"[^a-zA-Z]", "", word).upper()
    steps: list[str] = []

    if not cleaned:
        return "0000", ["Input contains no alphabetic letters."]

    first_letter = cleaned[0]
    first_code = SOUNDEX_MAP.get(first_letter, "0")
    steps.append(f"1. Keep first letter: '{first_letter}' (phonetic group: {first_code})")

    # تحويل الحروف إلى أرقام مع مراعاة قواعد H/W وحروف العلة
    encoded_digits: list[str] = []
    prev_code = first_code

    for char in cleaned[1:]:
        if char in {"H", "W"}:
            # H و W لا تفصل بين حرفين متشابهين في الكود
            continue
        code = SOUNDEX_MAP.get(char, "0")
        if code == "0":
            # حروف العلة A, E, I, O, U, Y تفصل بين الأكواد المتشابهة
            prev_code = "0"
        elif code != prev_code:
            encoded_digits.append(code)
            prev_code = code

    raw_digit_str = "".join(encoded_digits)
    steps.append(f"2. Map consonants & remove adjacent duplicates: '{raw_digit_str}'")

    soundex_code = (first_letter + raw_digit_str + "000")[:4]
    steps.append(f"3. Pad/Truncate to 4 characters: '{soundex_code}'")

    return soundex_code, steps


def build_soundex_index(
    raw_documents: dict[int, str]
) -> dict[str, dict[str, list[int]]]:
    """
    بناء فهرس Soundex: {soundex_code: {term: [doc_ids]}}
    """
    soundex_index: dict[str, dict[str, list[int]]] = {}

    for doc_id, text in raw_documents.items():
        tokens = set(extract_raw_alpha_tokens(text))
        for token in tokens:
            code, _ = generate_soundex(token)
            if code == "0000":
                continue
            if code not in soundex_index:
                soundex_index[code] = {}
            if token not in soundex_index[code]:
                soundex_index[code][token] = []
            soundex_index[code][token].append(doc_id)

    for code in soundex_index:
        for term in soundex_index[code]:
            soundex_index[code][term].sort()
        soundex_index[code] = dict(sorted(soundex_index[code].items()))

    return dict(sorted(soundex_index.items()))


def soundex_search(
    query: str, soundex_index: dict[str, dict[str, list[int]]]
) -> dict[str, object]:
    """
    البحث الصوتي عن الكلمات التي تشارك نفس كود Soundex.
    """
    tokens = extract_raw_alpha_tokens(query)
    if not tokens:
        return {
            "query_word": query,
            "code": None,
            "steps": [],
            "matched_terms": {},
            "all_docs": [],
            "error": "Please enter a valid alphabetic word.",
        }

    target_word = tokens[0]
    code, steps = generate_soundex(target_word)
    matched_terms = soundex_index.get(code, {})
    all_docs = sorted({doc_id for docs in matched_terms.values() for doc_id in docs})

    return {
        "query_word": target_word,
        "code": code,
        "steps": steps,
        "matched_terms": matched_terms,
        "all_docs": all_docs,
        "error": None,
    }