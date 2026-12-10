
import argparse
import time

from backend.database import (
    get_movies,
    get_movie_by_title,
    get_reviews_by_movie
)

from backend.retrieval import (
    bm25_search,
    keyword_search
)


def display_results(results, algorithm):

    print(f"\n=== {algorithm.upper()} RESULTS ===")

    if not results:
        print("No matching reviews found.")
        return

    for rank, review in enumerate(results, start=1):

        print("\n" + "-" * 70)

        print(f"Rank: {rank}")

        print(
            f"Relevance score: "
            f"{review['relevance_score']:.4f}"
        )

        print(
            f"Review ID: {review['review_id']}"
        )

        print(
            f"Critic: {review['critic_name']}"
        )

        print(
            f"Publication: "
            f"{review['publication_name']}"
        )

        print(
            f"Sentiment: {review['sentiment']}"
        )

        print(f"\n{review['review_text']}")


def main():

    parser = argparse.ArgumentParser(
        description="Movie Review Search Engine"
    )

    parser.add_argument(
        "--movie",
        type=str,
        help="Movie title"
    )

    parser.add_argument(
        "--query",
        type=str,
        help="Search query"
    )

    parser.add_argument(
        "--algorithm",
        choices=["bm25", "keyword", "both"],
        default="both"
    )

    parser.add_argument(
        "--top-k",
        type=int,
        default=10
    )

    parser.add_argument(
        "--k1",
        type=float,
        default=1.5
    )

    parser.add_argument(
        "--b",
        type=float,
        default=0.75
    )

    parser.add_argument(
        "--list-movies",
        action="store_true"
    )

    args = parser.parse_args()

    if args.list_movies:

        for movie in get_movies():

            print(
                f"{movie['title']} "
                f"({movie['review_count']} reviews)"
            )

        return

    if not args.movie or not args.query:
        parser.error(
            "--movie and --query are required"
        )

    if args.top_k <= 0:
        parser.error("--top-k must be positive")

    if args.k1 <= 0 or not 0 <= args.b <= 1:
        parser.error(
            "k1 must be positive and b must be "
            "between 0 and 1"
        )

    movie = get_movie_by_title(args.movie)

    if movie is None:
        print(f"Movie not found: {args.movie}")
        return

    reviews = get_reviews_by_movie(
        movie["movie_id"]
    )

    print("\n=== SEARCH INFORMATION ===")
    print(f"Movie: {movie['title']}")
    print(f"Query: {args.query}")
    print(f"Corpus size: {len(reviews)} reviews")
    print(f"Top K: {args.top_k}")

    if args.algorithm in ["bm25", "both"]:

        start = time.perf_counter()

        results = bm25_search(
            reviews,
            args.query,
            top_k=args.top_k,
            k1=args.k1,
            b=args.b
        )

        elapsed = time.perf_counter() - start

        display_results(results, "BM25")

        print(
            f"\nBM25 retrieval time: "
            f"{elapsed * 1000:.3f} ms"
        )

    if args.algorithm in ["keyword", "both"]:

        start = time.perf_counter()

        results = keyword_search(
            reviews,
            args.query,
            top_k=args.top_k
        )

        elapsed = time.perf_counter() - start

        display_results(results, "Keyword")

        print(
            f"\nKeyword retrieval time: "
            f"{elapsed * 1000:.3f} ms"
        )


if __name__ == "__main__":
    main()
