# Movie Review Search

This project ranks critic reviews for one movie by a topic, like acting, dialogue, or a scene. Try it at [movie-review-search-engine.vercel.app](https://movie-review-search-engine.vercel.app).

Search for a movie, type a topic, and pick **BM25** or **Keyword**. The highest-scoring reviews show up first. Keyword just counts how many of your terms appear in the review. BM25 gives a decimal score, and it may add a few related terms from the top reviews. Those terms show up above the results.

## How it works

The site is a React page with a Flask API. The reviews come from the [Clapper Rotten Tomatoes movies and reviews dataset](https://www.kaggle.com/datasets/andrezaza/clapper-massive-rotten-tomatoes-movies-and-reviews/versions/4?resource=download) on Kaggle (version 4). I loaded it into SQLite: 67,425 movies and 1,358,196 reviews. A search only loads the reviews for the movie you picked, then ranks those.

Before ranking, the text is lowercased, HTML entities are decoded, and it is split into words with `\b\w+\b`.

## BM25

The BM25 button runs BM25 twice. The code is `bm25_prf_search` in `backend/feedback.py`. The first pass ranks the movie’s reviews. The second pass ranks them again after query expansion, and that second score is what the page shows. Plain BM25, without the extra terms, is `bm25_search` in `backend/retrieval.py`.

For one movie, `N` is the number of reviews and `avgdl` is their average length in words. `tf(t, d)` is how often term `t` shows up in review `d`, and `df(t)` is how many of that movie’s reviews contain `t`. A rarer term gets a higher idf:

```text
idf(t) = ln(1 + (N - df(t) + 0.5) / (df(t) + 0.5))
```

Each query term adds this much to a review, and the review’s score is the sum:

```text
score(t, d) = idf(t) * (tf(t, d) * (k1 + 1)) / (tf(t, d) + k1 * (1 - b + b * |d| / avgdl))
```

I used `k1 = 1.5` and `b = 0.75`. `k1` stops a word from helping forever just because it is repeated: later copies count less than the first one. `b` is the length penalty. A long review has to use a word more often than a short one to get the same credit. If a query word is missing from the review, it adds nothing. Reviews with a score of 0 are left out.

## Query expansion

After the first ranking, I treat the top results as useful and borrow words from them. The user does not mark anything.

I take up to 5 reviews with a positive score. Then I count the words in those reviews and drop words that are already in the query, stopwords like “the” and “and” (the list is in `backend/feedback.py`), words shorter than 3 characters, and numbers. Each remaining word is scored as `count * idf(t)`, using the idf from the whole movie, and I keep the top 5.

Those words get added onto the original query, and BM25 runs again with the same idf and document lengths. Only the query changed, so a review can move up because it uses a word you did not type. The page lists the added words and highlights them in the reviews.
