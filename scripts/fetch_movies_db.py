import gzip
import os
import shutil
import urllib.request
from pathlib import Path

url = os.environ["MOVIES_DB_URL"]
downloaded = Path("backend/movies.db")
compressed = Path("backend/movies.db.gz")

urllib.request.urlretrieve(url, downloaded)

with open(downloaded, "rb") as source, gzip.open(compressed, "wb") as archive:
    shutil.copyfileobj(source, archive, length=1024 * 1024)

downloaded.unlink()