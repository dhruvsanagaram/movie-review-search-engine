import os
import urllib.request
from pathlib import Path

url = os.environ["MOVIES_DB_URL"]
destination = Path("backend/movies.db")
urllib.request.urlretrieve(url, destination)