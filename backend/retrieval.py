
import math
from collections import Counter

from backend.preprocessing import tokenize


class BM25:
    """
    Manual implementation of the Okapi BM25
    information retrieval algorithm.
    """

    def __init__(self, corpus, k1=1.5, b=0.75):

        if k1 <= 0:
            raise ValueError("k1 must be greater than 0")

        if not 0 <= b <= 1:
            raise ValueError("b must be between 0 and 1")

        self.corpus = corpus
        self.k1 = k1
        self.b = b

        self.N = len(corpus)

        self.doc_lengths = [
            len(document)
            for document in corpus
        ]

        self.avgdl = (
            sum(self.doc_lengths) / self.N
            if self.N > 0
            else 0.0
        )

        self.term_frequencies = [
            Counter(document)
            for document in corpus
        ]

        self.document_frequencies = Counter()

        for frequencies in self.term_frequencies:
            self.document_frequencies.update(
                frequencies.keys()
            )

        self.idf = {}

        for term, df in self.document_frequencies.items():

            self.idf[term] = math.log(
                1 + (self.N - df + 0.5)
                / (df + 0.5)
            )


    def score_document(self, query_tokens, doc_index):
        """
        Calculate the BM25 relevance score
        for a single document.
        """

        if self.N == 0 or self.avgdl == 0:
            return 0.0

        score = 0.0

        doc_length = self.doc_lengths[doc_index]

        frequencies = self.term_frequencies[doc_index]

        for term in query_tokens:

            tf = frequencies.get(term, 0)

            if tf == 0:
                continue

            idf = self.idf.get(term, 0.0)

            numerator = tf * (self.k1 + 1)

            length_norm = (
                1 - self.b
                + self.b * doc_length / self.avgdl
            )

            denominator = (
                tf + self.k1 * length_norm
            )

            term_score = (
                idf * numerator / denominator
            )

            score += term_score

        return score


    def get_scores(self, query_tokens):
        """
        Calculate BM25 scores for every
        document in the corpus.
        """

        return [
            self.score_document(query_tokens, i)
            for i in range(self.N)
        ]


def bm25_search(reviews, query, top_k=10,
                k1=1.5, b=0.75):
    """
    Rank movie reviews using manual BM25.
    """

    query_tokens = tokenize(query)

    if not reviews or not query_tokens or top_k <= 0:
        return []

    corpus = [
        tokenize(review["review_text"])
        for review in reviews
    ]

    bm25 = BM25(corpus, k1=k1, b=b)

    scores = bm25.get_scores(query_tokens)

    results = []

    for review, score in zip(reviews, scores):

        if score > 0:

            results.append({
                **review,
                "relevance_score": float(score)
            })

    results.sort(
        key=lambda review: review["relevance_score"],
        reverse=True
    )

    return results[:top_k]


def keyword_search(reviews, query, top_k=10):
    """
    Baseline retrieval algorithm.

    Score each review by the number of
    distinct query terms it contains.
    """

    query_terms = set(tokenize(query))

    if not reviews or not query_terms or top_k <= 0:
        return []

    results = []

    for review in reviews:

        review_terms = set(
            tokenize(review["review_text"])
        )

        matching_terms = query_terms.intersection(
            review_terms
        )

        score = len(matching_terms)

        if score > 0:

            results.append({
                **review,
                "relevance_score": score
            })

    results.sort(
        key=lambda review: review["relevance_score"],
        reverse=True
    )

    return results[:top_k]
