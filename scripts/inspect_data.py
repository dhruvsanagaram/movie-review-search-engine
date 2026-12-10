import pandas as pd

movies = pd.read_csv(
    "data/raw/rotten_tomatoes_movies.csv",
    nrows=5
)

reviews = pd.read_csv(
    "data/raw/rotten_tomatoes_movie_reviews.csv",
    nrows=5
)

print("\n=== MOVIE COLUMNS ===")
print(movies.columns.tolist())

print("\n=== SAMPLE MOVIES ===")
print(movies.head().to_string())

print("\n=== REVIEW COLUMNS ===")
print(reviews.columns.tolist())

print("\n=== SAMPLE REVIEWS ===")
print(reviews.head().to_string())

