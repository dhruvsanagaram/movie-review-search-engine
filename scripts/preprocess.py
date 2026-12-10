
import pandas as pd
import sqlite3
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent

RAW_DIR = ROOT / "data" / "raw"
PROCESSED_DIR = ROOT / "data" / "processed"

MOVIES_FILE = RAW_DIR / "rotten_tomatoes_movies.csv"
REVIEWS_FILE = RAW_DIR / "rotten_tomatoes_movie_reviews.csv"

DB_PATH = PROCESSED_DIR / "movies.db"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)


print("Loading datasets...")

movies = pd.read_csv(
    MOVIES_FILE,
    dtype={"id": "string"},
    low_memory=False
)

reviews = pd.read_csv(
    REVIEWS_FILE,
    dtype={"id": "string", "reviewId": "string"},
    low_memory=False
)

print(f"Original movies: {len(movies):,}")
print(f"Original reviews: {len(reviews):,}")


movies = movies.dropna(subset=["id", "title"]).copy()

movies["id"] = movies["id"].str.strip()
movies["title"] = movies["title"].str.strip()

movies = movies[
    (movies["id"] != "") &
    (movies["title"] != "")
]

movies = movies.drop_duplicates(subset=["id"])

print(f"Valid movies: {len(movies):,}")


reviews = reviews.dropna(
    subset=["id", "reviewId", "reviewText"]
).copy()

reviews["id"] = reviews["id"].str.strip()
reviews["reviewId"] = reviews["reviewId"].str.strip()

reviews["reviewText"] = (
    reviews["reviewText"]
    .str.replace(r"\s+", " ", regex=True)
    .str.strip()
)

reviews = reviews[
    (reviews["reviewText"] != "") &
    (reviews["id"] != "") &
    (reviews["reviewId"] != "")
]

reviews = reviews.drop_duplicates(
    subset=["reviewId"]
)

reviews = reviews.drop_duplicates(
    subset=["id", "reviewText"]
)

reviews = reviews[
    reviews["id"].isin(movies["id"])
].copy()

print(f"Valid reviews: {len(reviews):,}")


review_counts = reviews["id"].value_counts()
selected_ids = review_counts.index

movies = movies[
    movies["id"].isin(selected_ids)
].copy()

reviews = reviews[
    reviews["id"].isin(selected_ids)
].copy()

movies["review_count"] = movies["id"].map(review_counts)

print(f"Selected movies: {len(movies):,}")
print(f"Selected reviews: {len(reviews):,}")


movies = movies.rename(columns={
    "id": "movie_id",
    "releaseDateTheaters": "release_date",
    "tomatoMeter": "critic_score",
    "audienceScore": "audience_score"
})

if "publicationName" not in reviews.columns:
    reviews = reviews.rename(columns={
        "publicatioName": "publicationName"
    })

reviews = reviews.rename(columns={
    "id": "movie_id",
    "reviewId": "review_id",
    "reviewText": "review_text",
    "criticName": "critic_name",
    "publicationName": "publication_name",
    "originalScore": "original_score",
    "scoreSentiment": "sentiment",
    "reviewUrl": "review_url",
    "reviewState": "review_state"
})


if "sentiment" not in reviews.columns:
    reviews["sentiment"] = pd.NA

if "review_state" not in reviews.columns:
    reviews["review_state"] = pd.NA

sentiment_map = {
    "positive": "positive",
    "negative": "negative",
    "fresh": "positive",
    "rotten": "negative"
}

reviews["sentiment"] = (
    reviews["sentiment"]
    .astype("string")
    .str.strip()
    .str.lower()
    .map(sentiment_map)
)

fallback = (
    reviews["review_state"]
    .astype("string")
    .str.strip()
    .str.lower()
    .map(sentiment_map)
)

reviews["sentiment"] = (
    reviews["sentiment"]
    .fillna(fallback)
    .fillna("unknown")
)


movie_columns = [
    "movie_id",
    "title",
    "release_date",
    "genre",
    "director",
    "synopsis",
    "critic_score",
    "audience_score",
    "review_count"
]

review_columns = [
    "review_id",
    "movie_id",
    "review_text",
    "critic_name",
    "publication_name",
    "original_score",
    "sentiment",
    "review_url"
]

for column in movie_columns:
    if column not in movies.columns:
        print(f"Missing optional movie column: {column}")
        movies[column] = None

for column in review_columns:
    if column not in reviews.columns:
        print(f"Missing optional review column: {column}")
        reviews[column] = None

movies = movies[movie_columns].copy()
reviews = reviews[review_columns].copy()

for column in ["critic_score", "audience_score"]:
    movies[column] = pd.to_numeric(
        movies[column], errors="coerce"
    )
    movies[column] = movies[column].where(
        movies[column].between(0, 100)
    )

movies["release_date"] = pd.to_datetime(
    movies["release_date"],
    errors="coerce"
).dt.strftime("%Y-%m-%d")


print("\nCreating SQLite database...")

with sqlite3.connect(DB_PATH) as conn:

    conn.execute("PRAGMA foreign_keys = ON")

    conn.executescript("""
        DROP TABLE IF EXISTS reviews;
        DROP TABLE IF EXISTS movies;

        CREATE TABLE movies (
            movie_id TEXT PRIMARY KEY NOT NULL,
            title TEXT NOT NULL,
            release_date TEXT,
            genre TEXT,
            director TEXT,
            synopsis TEXT,
            critic_score REAL,
            audience_score REAL,
            review_count INTEGER NOT NULL
        );

        CREATE TABLE reviews (
            review_id TEXT PRIMARY KEY NOT NULL,
            movie_id TEXT NOT NULL,
            review_text TEXT NOT NULL,
            critic_name TEXT,
            publication_name TEXT,
            original_score TEXT,
            sentiment TEXT,
            review_url TEXT,

            FOREIGN KEY (movie_id)
                REFERENCES movies(movie_id)
        );
    """)

    movies.to_sql(
        "movies",
        conn,
        if_exists="append",
        index=False
    )

    reviews.to_sql(
        "reviews",
        conn,
        if_exists="append",
        index=False
    )

    conn.execute("""
        CREATE INDEX idx_reviews_movie_id
        ON reviews(movie_id)
    """)


print("\n=== PREPROCESSING COMPLETE ===")

print(f"Database: {DB_PATH}")
print(f"Total movies: {len(movies):,}")
print(f"Total reviews: {len(reviews):,}")

print("\n=== SELECTED MOVIES ===")

print(movies["review_count"].describe())

print("\n=== SENTIMENT DISTRIBUTION ===")

print(reviews["sentiment"].value_counts())
