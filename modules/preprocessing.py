import re
from nltk.stem import PorterStemmer

STOP_WORDS: set[str] = {
    "a", "also", "an", "and", "as", "at", "be", "but",
    "by", "can", "could", "do", "for", "from", "go", "have",
    "he", "her", "here", "his", "how", "i", "if", "in",
    "into", "it", "its", "my", "of", "on", "or", "our",
    "say", "she", "that", "the", "their", "there", "therefore", "they",
    "this", "these", "those", "through", "to", "until", "we", "what",
    "when", "where", "which", "while", "who", "with", "would", "you",
    "your", "about", "over", "under", "between",
}

stemmer = PorterStemmer()


def preprocess_text(text: str, use_stemming: bool = True) -> list[str]:
    """
    Case Folding -> Tokenization -> Stop Word Removal -> Stemming.
    """
    text = text.lower()
    tokens = re.findall(r"\b\w+\b", text)
    filtered_tokens = [
        word for word in tokens
        if word.isalpha() and word not in STOP_WORDS and len(word) > 1
    ]
    if use_stemming:
        return [stemmer.stem(word) for word in filtered_tokens]
    return filtered_tokens


def preprocess_step_by_step(text: str) -> dict[str, object]:
    """
    إرجاع تفاصيل كل خطوة في الـ Preprocessing لعرضها في الواجهة.
    """
    lowercased = text.lower()
    tokens = re.findall(r"\b\w+\b", lowercased)
    without_stopwords = [
        word for word in tokens
        if word.isalpha() and word not in STOP_WORDS and len(word) > 1
    ]
    stemmed = [stemmer.stem(word) for word in without_stopwords]

    return {
        "original": text,
        "lowercased": lowercased,
        "tokens": tokens,
        "without_stopwords": without_stopwords,
        "stemmed": stemmed,
    }


def extract_raw_alpha_tokens(text: str) -> list[str]:
    """
    استخراج الكلمات الأبجدية بدون Stemming لاستخدامها في فهرس Soundex الصوتي.
    """
    return re.findall(r"\b[a-zA-Z]+\b", text.lower())


def preprocess_corpus(
    documents: dict[int, str], use_stemming: bool = True
) -> dict[int, list[str]]:
    return {
        doc_id: preprocess_text(text, use_stemming=use_stemming)
        for doc_id, text in documents.items()
    }