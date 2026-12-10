from collections import Counter

from backend.preprocessing import tokenize
from backend.retrieval import BM25


FEEDBACK_DOCUMENTS = 5
EXPANSION_TERMS = 5

STOP_WORDS = frozenset({
    "a", "an", "the", "and", "or", "but", "if", "then",
    "else", "when", "while", "of", "at", "by", "for",
    "with", "about", "against", "between", "into",
    "through", "during", "before", "after", "above",
    "below", "to", "from", "up", "down", "in", "out",
    "on", "off", "over", "under", "again", "further",
    "once", "here", "there", "all", "any", "both",
    "each", "few", "more", "most", "other", "some",
    "such", "no", "nor", "not", "only", "own", "same",
    "so", "than", "too", "very", "can", "will", "just",
    "don", "should", "now", "is", "are", "was", "were",
    "be", "been", "being", "have", "has", "had", "do",
    "does", "did", "doing", "this", "that", "these",
    "those", "i", "me", "my", "we", "our", "you", "your",
    "he", "him", "his", "she", "her", "it", "its",
    "they", "them", "their", "what", "which", "who",
    "whom", "as", "until", "because",
})


def bm25_prf_search(reviews, query, top_k=10,
                    k1=1.5, b=0.75):
    """
    Rank reviews with BM25, then expand the query
    from the first results and rank again.
    """

    query_tokens = tokenize(query)

    if not reviews or not query_tokens or top_k <= 0:
        return [], []

    corpus = [
        tokenize(review["review_text"])
        for review in reviews
    ]

    bm25 = BM25(corpus, k1=k1, b=b)

    initial_scores = bm25.get_scores(query_tokens)

    feedback_indices = [
        index
        for index, score in sorted(
            enumerate(initial_scores),
            key=lambda item: item[1],
            reverse=True,
        )
        if score > 0
    ][:FEEDBACK_DOCUMENTS]

    expansion_terms = _expansion_terms(
        bm25,
        corpus,
        feedback_indices,
        query_tokens,
    )

    expanded_tokens = list(dict.fromkeys(
        query_tokens + expansion_terms
    ))

    scores = bm25.get_scores(expanded_tokens)

    results = []

    for review, score in zip(reviews, scores):

        if score > 0:

            results.append({
                **review,
                "relevance_score": float(score),
            })

    results.sort(
        key=lambda review: review["relevance_score"],
        reverse=True,
    )

    return results[:top_k], expansion_terms


def _expansion_terms(bm25, corpus, feedback_indices,
                     query_tokens):
    """
    Choose expansion terms with TF-IDF over the
    reviews returned by the first BM25 pass.
    """

    if not feedback_indices:
        return []

    query_terms = set(query_tokens)
    counts = Counter()

    for index in feedback_indices:
        counts.update(corpus[index])

    scored_terms = []

    for term, frequency in counts.items():

        if (
            term in query_terms
            or term in STOP_WORDS
            or len(term) < 3
            or term.isdigit()
        ):
            continue

        idf = bm25.idf.get(term, 0.0)

        if idf <= 0:
            continue

        scored_terms.append((frequency * idf, term))

    scored_terms.sort(
        key=lambda item: (-item[0], item[1])
    )

    return [
        term
        for _, term in scored_terms[:EXPANSION_TERMS]
    ]
