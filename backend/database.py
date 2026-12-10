
import sqlite3
from pathlib import Path
from contextlib import closing
import html


ROOT_DIR = Path(__file__).resolve().parent.parent

BUNDLED_DB_PATH = Path(__file__).resolve().parent / "movies.db"
DB_PATH = (
    BUNDLED_DB_PATH
    if BUNDLED_DB_PATH.exists()
    else ROOT_DIR / "data" / "processed" / "movies.db"
)


def get_connection():
    """
    Create a connection to the SQLite database.
    """

    if not DB_PATH.exists():
        raise FileNotFoundError(
            f"Database not found: {DB_PATH}"
        )

    conn = sqlite3.connect(
        f"{DB_PATH.resolve().as_uri()}?mode=ro",
        uri=True,
    )

    conn.row_factory = sqlite3.Row

    return conn


def get_movies():
    """
    Retrieve all available movies.
    """

    with closing(get_connection()) as conn:

        rows = conn.execute("""
            SELECT *
            FROM movies
            ORDER BY title, movie_id
        """).fetchall()

        return [dict(row) for row in rows]


def search_movies(query, limit=20):
    """
    Find movies whose titles contain the query.
    """

    escaped = (
        query.replace("\\", "\\\\")
        .replace("%", "\\%")
        .replace("_", "\\_")
    )

    with closing(get_connection()) as conn:

        rows = conn.execute("""
            SELECT movie_id, title, release_date
            FROM movies
            WHERE title LIKE ? ESCAPE '\\' COLLATE NOCASE
            ORDER BY title, movie_id
            LIMIT ?
        """, (f"%{escaped}%", limit)).fetchall()

        return [dict(row) for row in rows]


def get_movie_by_title(title):
    """
    Retrieve a movie using its exact title,
    ignoring capitalization.
    """

    with closing(get_connection()) as conn:

        rows = conn.execute("""
            SELECT *
            FROM movies
            WHERE title = ? COLLATE NOCASE
            ORDER BY movie_id
        """, (title,)).fetchall()

        if not rows:
            return None

        if len(rows) > 1:
            raise ValueError(
                f"Multiple movies found for title: {title}"
            )

        return dict(rows[0])


def get_reviews_by_movie(movie_id):

    with closing(get_connection()) as conn:

        rows = conn.execute("""
            SELECT *
            FROM reviews
            WHERE movie_id = ?
            ORDER BY review_id
        """, (movie_id,)).fetchall()

        reviews = [dict(row) for row in rows]

        for review in reviews:
            review["review_text"] = html.unescape(
                review["review_text"]
            )

        return reviews


def get_movie_by_id(movie_id):
    """
    Retrieve a movie using its unique movie ID.
    """

    with closing(get_connection()) as conn:

        row = conn.execute("""
            SELECT *
            FROM movies
            WHERE movie_id = ?
        """, (movie_id,)).fetchone()

        if row is None:
            return None

        return dict(row)

