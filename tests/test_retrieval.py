
import math

import pytest

from backend.preprocessing import tokenize

from backend.retrieval import (
    BM25,
    bm25_search,
    keyword_search
)


def test_tokenization():

    assert tokenize(
        "The action scenes are excellent!"
    ) == [
        "the",
        "action",
        "scenes",
        "are",
        "excellent"
    ]


def test_empty_tokenization():

    assert tokenize("") == []


def test_html_decoding():

    assert tokenize(
        "Great&#44; entertaining movie&#46;"
    ) == [
        "great",
        "entertaining",
        "movie"
    ]


def test_document_lengths():

    corpus = [
        ["action", "scenes"],
        ["action", "action", "movie"]
    ]

    bm25 = BM25(corpus)

    assert bm25.doc_lengths == [2, 3]

    assert bm25.avgdl == pytest.approx(2.5)


def test_term_frequency():

    corpus = [
        ["action", "action", "movie"],
        ["dialogue", "acting"]
    ]

    bm25 = BM25(corpus)

    assert bm25.term_frequencies[0]["action"] == 2


def test_document_frequency():

    corpus = [
        ["action", "action"],
        ["action", "scenes"],
        ["acting", "dialogue"]
    ]

    bm25 = BM25(corpus)

    assert bm25.document_frequencies["action"] == 2

    assert bm25.document_frequencies["scenes"] == 1


def test_idf():

    corpus = [
        ["action"],
        ["action"],
        ["dialogue"]
    ]

    bm25 = BM25(corpus)

    expected_idf = math.log(
        1 + (3 - 2 + 0.5) / (2 + 0.5)
    )

    assert bm25.idf["action"] == pytest.approx(
        expected_idf
    )


def test_exact_bm25_score():

    corpus = [
        ["action", "scenes"],
        ["action", "action", "movie"]
    ]

    bm25 = BM25(corpus, k1=1.5, b=0.75)


    idf = math.log(1.2)

    expected_score = (
        idf * 2.5 / 2.275
    )

    actual_score = bm25.score_document(
        ["action"], 0
    )

    assert actual_score == pytest.approx(
        expected_score
    )


def test_no_matching_terms():

    bm25 = BM25([
        ["action", "scenes"],
        ["acting", "dialogue"]
    ])

    scores = bm25.get_scores(["unrelated"])

    assert scores == [0.0, 0.0]


def test_term_frequency_ranking():

    reviews = [
        {
            "review_id": "1",
            "review_text": "action movie movie"
        },
        {
            "review_id": "2",
            "review_text": "action action movie"
        }
    ]

    results = bm25_search(reviews, "action")

    assert results[0]["review_id"] == "2"


def test_document_length_normalization():

    reviews = [
        {
            "review_id": "1",
            "review_text": "action"
        },
        {
            "review_id": "2",
            "review_text": "action movie scenes story"
        }
    ]

    results = bm25_search(reviews, "action")

    assert results[0]["review_id"] == "1"


def test_keyword_matching():

    reviews = [
        {
            "review_id": "1",
            "review_text": "action action action"
        },
        {
            "review_id": "2",
            "review_text": "action scenes"
        }
    ]

    results = keyword_search(
        reviews, "action scenes"
    )

    assert results[0]["review_id"] == "2"

    assert results[0]["relevance_score"] == 2

    assert results[1]["relevance_score"] == 1


def test_top_k():

    reviews = [
        {
            "review_id": str(i),
            "review_text": "action movie"
        }
        for i in range(10)
    ]

    assert len(
        bm25_search(reviews, "action", top_k=3)
    ) == 3


def test_empty_query():

    reviews = [
        {"review_text": "action movie"}
    ]

    assert bm25_search(reviews, "") == []

    assert keyword_search(reviews, "") == []


def test_empty_corpus():

    assert bm25_search([], "action") == []

    assert keyword_search([], "action") == []


def test_stable_tie_order():

    reviews = [
        {
            "review_id": "1",
            "review_text": "action movie"
        },
        {
            "review_id": "2",
            "review_text": "action movie"
        }
    ]

    results = bm25_search(reviews, "action")

    assert [
        review["review_id"] for review in results
    ] == ["1", "2"]
