
import pytest

from backend.app import app


@pytest.fixture
def client():

    app.config["TESTING"] = True

    with app.test_client() as client:
        yield client


@pytest.fixture
def movie_id(client):

    response = client.get("/api/movies/parasite_2019")

    assert response.status_code == 200

    movie = response.get_json()

    assert movie["movie_id"] == "parasite_2019"

    assert movie["title"] == "Parasite"

    return movie["movie_id"]


def test_get_movies(client):

    empty = client.get("/api/movies")

    assert empty.status_code == 200

    assert empty.get_json() == {
        "count": 0,
        "movies": []
    }

    response = client.get(
        "/api/movies",
        query_string={"q": "Parasite"}
    )

    assert response.status_code == 200

    data = response.get_json()

    assert data["count"] == len(data["movies"])

    assert data["count"] > 0

    for movie in data["movies"]:

        assert set(movie) == {
            "movie_id",
            "title",
            "release_date"
        }

        assert "parasite" in movie["title"].lower()


def test_get_movie_details(client, movie_id):

    response = client.get(
        f"/api/movies/{movie_id}"
    )

    assert response.status_code == 200

    data = response.get_json()

    assert data["movie_id"] == movie_id

    assert data["title"] == "Parasite"

    assert data["review_count"] >= 100


def test_movie_poster(client, monkeypatch):

    monkeypatch.setattr(
        "backend.app.get_poster_url",
        lambda movie: (
            "https://upload.wikimedia.org/wikipedia/en/example.jpg"
        ),
    )

    response = client.get(
        "/api/movies/parasite_2019/poster"
    )

    assert response.status_code == 200

    assert response.get_json()["poster_url"].startswith(
        "https://upload.wikimedia.org/"
    )


def test_movie_poster_not_found(client):

    response = client.get(
        "/api/movies/invalid_movie_id/poster"
    )

    assert response.status_code == 404


def test_movie_not_found(client):

    response = client.get(
        "/api/movies/invalid_movie_id"
    )

    assert response.status_code == 404

    assert "error" in response.get_json()


def test_bm25_search(client, movie_id):

    response = client.post(
        "/api/search",
        json={
            "movie_id": movie_id,
            "query": "class inequality",
            "method": "bm25",
            "top_k": 10
        }
    )

    assert response.status_code == 200

    data = response.get_json()

    assert data["method"] == "bm25"

    assert data["result_count"] == 10

    assert len(data["results"]) == 10

    assert data["corpus_size"] >= 100

    assert isinstance(data["expansion_terms"], list)

    assert len(data["expansion_terms"]) <= 5

    query_terms = {"class", "inequality"}

    assert query_terms.isdisjoint(data["expansion_terms"])

    for term in data["expansion_terms"]:
        assert term in data["expanded_query"]


def test_keyword_search(client, movie_id):

    response = client.post(
        "/api/search",
        json={
            "movie_id": movie_id,
            "query": "class inequality",
            "method": "keyword",
            "top_k": 10
        }
    )

    assert response.status_code == 200

    data = response.get_json()

    assert data["method"] == "keyword"

    assert data["result_count"] == 10


def test_results_sorted_by_score(client, movie_id):

    response = client.post(
        "/api/search",
        json={
            "movie_id": movie_id,
            "query": "class inequality",
            "method": "bm25"
        }
    )

    assert response.status_code == 200

    results = response.get_json()["results"]

    scores = [
        review["relevance_score"]
        for review in results
    ]

    assert scores == sorted(
        scores,
        reverse=True
    )


def test_result_ranks(client, movie_id):

    response = client.post(
        "/api/search",
        json={
            "movie_id": movie_id,
            "query": "class inequality",
            "top_k": 5
        }
    )

    assert response.status_code == 200

    results = response.get_json()["results"]

    ranks = [
        review["rank"]
        for review in results
    ]

    assert ranks == [1, 2, 3, 4, 5]


def test_top_k(client, movie_id):

    response = client.post(
        "/api/search",
        json={
            "movie_id": movie_id,
            "query": "class inequality",
            "top_k": 3
        }
    )

    assert response.status_code == 200

    data = response.get_json()

    assert data["result_count"] == 3

    assert len(data["results"]) == 3


def test_sentiment_labels(client, movie_id):

    response = client.post(
        "/api/search",
        json={
            "movie_id": movie_id,
            "query": "class inequality"
        }
    )

    assert response.status_code == 200

    results = response.get_json()["results"]

    assert len(results) > 0

    for review in results:

        assert review["sentiment"] in [
            "positive",
            "negative"
        ]


def test_movie_filtering(client, movie_id):

    response = client.post(
        "/api/search",
        json={
            "movie_id": movie_id,
            "query": "class inequality"
        }
    )

    assert response.status_code == 200

    results = response.get_json()["results"]

    assert len(results) > 0

    for review in results:

        assert review["movie_id"] == movie_id


def test_no_matching_reviews(client, movie_id):

    response = client.post(
        "/api/search",
        json={
            "movie_id": movie_id,
            "query": "xyznonexistentword123"
        }
    )

    assert response.status_code == 200

    data = response.get_json()

    assert data["result_count"] == 0

    assert data["results"] == []

    assert data["expansion_terms"] == []


def test_missing_query(client, movie_id):

    response = client.post(
        "/api/search",
        json={
            "movie_id": movie_id
        }
    )

    assert response.status_code == 400


def test_missing_movie_id(client):

    response = client.post(
        "/api/search",
        json={
            "query": "action scenes"
        }
    )

    assert response.status_code == 400


def test_invalid_method(client, movie_id):

    response = client.post(
        "/api/search",
        json={
            "movie_id": movie_id,
            "query": "class inequality",
            "method": "invalid"
        }
    )

    assert response.status_code == 400


def test_invalid_top_k(client, movie_id):

    response = client.post(
        "/api/search",
        json={
            "movie_id": movie_id,
            "query": "class inequality",
            "top_k": -5
        }
    )

    assert response.status_code == 400


def test_search_invalid_movie(client):

    response = client.post(
        "/api/search",
        json={
            "movie_id": "invalid_movie_id",
            "query": "action scenes"
        }
    )

    assert response.status_code == 404


def test_invalid_json(client):

    response = client.post(
        "/api/search",
        data="invalid json",
        content_type="application/json"
    )

    assert response.status_code == 400


def test_invalid_query_type(client, movie_id):

    response = client.post(
        "/api/search",
        json={
            "movie_id": movie_id,
            "query": 123
        }
    )

    assert response.status_code == 400


def test_cors_headers(client):

    response = client.get(
        "/api/movies",
        headers={
            "Origin": "http://localhost:5173"
        }
    )

    assert response.headers.get(
        "Access-Control-Allow-Origin"
    ) == "http://localhost:5173"
