import json
import re
import threading
import urllib.error
import urllib.parse
import urllib.request


USER_AGENT = (
    "MovieReviewSearchEngine/1.0 "
    "(CS410 educational project)"
)

ALLOWED_IMAGE_HOST = "upload.wikimedia.org"

_cache = {}
_cache_lock = threading.Lock()


def get_poster_url(movie):
    """
    Return a poster URL for a movie, or None.

    Network failures are not cached, so a later
    request can try again.
    """

    movie_id = movie["movie_id"]

    with _cache_lock:
        if movie_id in _cache:
            return _cache[movie_id]

    try:
        poster_url = _lookup_poster(
            movie.get("title") or "",
            movie.get("release_date"),
            movie.get("director"),
        )
    except (OSError, urllib.error.URLError, json.JSONDecodeError):
        return None

    with _cache_lock:
        _cache[movie_id] = poster_url

    return poster_url


def _lookup_poster(title, release_date, director):
    year = _year(release_date)
    seen = set()

    def consider(page_title):
        if not page_title or page_title in seen:
            return None

        seen.add(page_title)
        return _poster_for_page(page_title)

    if year:
        poster_url = consider(f"{title} ({year} film)")

        if poster_url:
            return poster_url

    for page_title in _search_pages(title, year, director):
        poster_url = consider(page_title)

        if poster_url:
            return poster_url

    for page_title in (f"{title} (film)", title):
        poster_url = consider(page_title)

        if poster_url:
            return poster_url

    return None


def _poster_for_page(page_title):
    summary = _fetch_json(
        "https://en.wikipedia.org/api/rest_v1/page/summary/"
        + urllib.parse.quote(page_title)
    )

    if not summary or not _is_film(summary):
        return None

    return _image_url(summary)


def _search_pages(title, year, director):
    queries = []

    if year:
        queries.append(f'"{title}" {year} film')

    primary_director = _primary_director(director)

    if primary_director:
        queries.append(f'"{title}" {primary_director}')

    queries.append(f'"{title}" film')

    found = []

    for query in queries:
        if found:
            break

        payload = _fetch_json(
            "https://en.wikipedia.org/w/api.php?"
            + urllib.parse.urlencode({
                "action": "query",
                "list": "search",
                "srsearch": query,
                "srlimit": 5,
                "format": "json",
            })
        )

        hits = (
            (payload or {})
            .get("query", {})
            .get("search", [])
        )

        ranked = sorted(
            hits,
            key=lambda hit: _score(hit["title"], title, year),
            reverse=True,
        )

        found = [
            hit["title"]
            for hit in ranked
            if _score(hit["title"], title, year) >= 20
        ]

    return found


def _score(page_title, title, year):
    lowered = page_title.lower()
    film_title = title.lower()

    if "disambiguation" in lowered:
        return -100

    score = 0

    if lowered == film_title:
        score += 40

    if lowered.startswith(film_title):
        score += 15

    if year and f"({year} film)" in lowered:
        score += 100
    elif re.search(r"\(\d{4} film\)", lowered):
        score += 35
    elif "(film)" in lowered or lowered.endswith(" film"):
        score += 25

    years = re.findall(r"\((\d{4})", page_title)

    if year and years and year not in years:
        score -= 80

    for word in (
        "novel",
        "comics",
        "miniseries",
        "soundtrack",
        "album",
        "mythology",
        "episode",
    ):
        if word in lowered:
            score -= 40

    return score


def _is_film(summary):
    description = (summary.get("description") or "").lower()
    page_title = (summary.get("title") or "").lower()

    return "film" in description or "film" in page_title


def _image_url(summary):
    for key in ("originalimage", "thumbnail"):
        source = (summary.get(key) or {}).get("source")

        if not source:
            continue

        host = urllib.parse.urlparse(source).hostname

        if host == ALLOWED_IMAGE_HOST:
            return source

    return None


def _fetch_json(url):
    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "application/json",
        },
    )

    try:
        with urllib.request.urlopen(request, timeout=5) as response:
            return json.load(response)
    except urllib.error.HTTPError as error:
        if error.code == 404:
            return None

        raise


def _year(release_date):
    if not isinstance(release_date, str):
        return None

    match = re.match(r"(\d{4})", release_date)
    return match.group(1) if match else None


def _primary_director(director):
    if not isinstance(director, str):
        return None

    primary = director.split(",")[0].strip()
    return primary or None
