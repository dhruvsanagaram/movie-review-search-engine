
import gzip
import shutil
import sqlite3
import threading
from pathlib import Path
from contextlib import closing
import html


ROOT_DIR = Path(__file__).resolve().parent.parent

COMPRESSED_DB_PATH = Path(__file__).resolve().parent / "movies.db.gz"
LOCAL_DB_PATH = ROOT_DIR / "data" / "processed" / "movies.db"
RUNTIME_DB_PATH = Path("/tmp/movies.db")

_unpack_lock = threading.Lock()


def get_db_path():
    """
    Return the SQLite file for this process.

    Vercel can package the compressed database, then this
    function unpacks it onto the writable temporary disk.
    """

    if not COMPRESSED_DB_PATH.exists():
        return LOCAL_DB_PATH

    with _unpack_lock:
        if not RUNTIME_DB_PATH.exists():
            partial_path = RUNTIME_DB_PATH.with_suffix(".db.partial")

            with gzip.open(COMPRESSED_DB_PATH, "rb") as source, open(
                partial_path, "wb"
            ) as destination:
                shutil.copyfileobj(source, destination, length=1024 * 1024)

            partial_path.replace(RUNTIME_DB_PATH)

    return RUNTIME_DB_PATH


def get_connection():
    """
    Create a connection to the SQLite database.
    """

    db_path = get_db_path()

    if not db_path.exists():
        raise FileNotFoundError(
            f"Database not found: {db_path}"
        )

    conn = sqlite3.connect(
        f"{db_path.resolve().as_uri()}?mode=ro",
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

