
import time
import html

from flask import Flask, request, jsonify
from flask_cors import CORS

from backend.database import (
    search_movies,
    get_movie_by_id,
    get_reviews_by_movie
)

from backend.preprocessing import tokenize

from backend.retrieval import keyword_search

from backend.feedback import bm25_prf_search

from backend.posters import get_poster_url


app = Flask(__name__)


CORS(
    app,
    resources={
        r"/api/*": {
            "origins": [
                "http://localhost:5173",
                "http://127.0.0.1:5173"
            ]
        }
    }
)


@app.get("/api/movies")
def list_movies():

    query = request.args.get("q", "")

    if not isinstance(query, str) or not query.strip():

        return jsonify({
            "count": 0,
            "movies": []
        }), 200

    movies = search_movies(query.strip())

    return jsonify({
        "count": len(movies),
        "movies": movies
    }), 200


@app.get("/api/movies/<movie_id>")
def movie_details(movie_id):

    movie = get_movie_by_id(movie_id)

    if movie is None:

        return jsonify({
            "error": "Movie not found"
        }), 404

    return jsonify(movie), 200


@app.get("/api/movies/<movie_id>/poster")
def movie_poster(movie_id):

    movie = get_movie_by_id(movie_id)

    if movie is None:

        return jsonify({
            "error": "Movie not found"
        }), 404

    return jsonify({
        "poster_url": get_poster_url(movie)
    }), 200


@app.post("/api/search")
def search():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):

        return jsonify({
            "error": "A valid JSON object is required"
        }), 400

    movie_id = data.get("movie_id")
    query = data.get("query", "")
    method = data.get("method", "bm25")
    top_k = data.get("top_k", 10)

    if not isinstance(movie_id, str) or not movie_id.strip():

        return jsonify({
            "error": "A valid movie_id is required"
        }), 400

    if not isinstance(query, str) or not tokenize(query):

        return jsonify({
            "error": "A non-empty search query is required"
        }), 400

    query = query.strip()

    if method not in ("bm25", "keyword"):

        return jsonify({
            "error": "Invalid retrieval method",
            "allowed_methods": ["bm25", "keyword"]
        }), 400

    if type(top_k) is not int or not 1 <= top_k <= 100:

        return jsonify({
            "error": "top_k must be an integer between 1 and 100"
        }), 400

    movie = get_movie_by_id(movie_id)

    if movie is None:

        return jsonify({
            "error": "Movie not found"
        }), 404

    reviews = get_reviews_by_movie(movie_id)

    start_time = time.perf_counter()

    expansion_terms = []

    if method == "bm25":

        results, expansion_terms = bm25_prf_search(
            reviews,
            query,
            top_k=top_k
        )

    else:

        results = keyword_search(
            reviews,
            query,
            top_k=top_k
        )

    elapsed_ms = (
        time.perf_counter() - start_time
    ) * 1000

    ranked_results = []

    for rank, review in enumerate(results, start=1):

        ranked_results.append({
            **review,
            "rank": rank,
            "review_text": html.unescape(
                review["review_text"]
            ),
            "relevance_score": round(
                review["relevance_score"], 6
            )
        })

    return jsonify({
        "movie_id": movie_id,
        "movie_title": movie["title"],
        "query": query,
        "expansion_terms": expansion_terms,
        "expanded_query": (
            f"{query} {' '.join(expansion_terms)}"
            if expansion_terms
            else query
        ),
        "method": method,
        "top_k": top_k,
        "corpus_size": len(reviews),
        "result_count": len(ranked_results),
        "retrieval_time_ms": round(elapsed_ms, 3),
        "results": ranked_results
    }), 200


if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )
