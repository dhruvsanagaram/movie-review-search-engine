# Movie Review Search

This project ranks critic reviews for one movie by a topic, like acting, dialogue, or a scene. Try it at [movie-review-search-engine.vercel.app](https://movie-review-search-engine.vercel.app).

## How to use it

Open the site and type part of a title in **Film**. A short list of matches shows up, and you click the movie you want. The page then shows the year, director, genre, a short synopsis, the critic and audience scores, how many reviews it has, and a poster when one is available.

After the movie loads, type what you want to read about in **Topic**. Something short works, like `action scenes`, `dialogue`, or an actor’s name. Under **Ranking**, pick **BM25** or **Keyword**, and choose whether to show 5, 10, 20, or 50 reviews. The default is 10. Then press **Search**.

The matching reviews come back with the highest score first. Each one shows the rank, the critic, the publication, the review text, a positive or negative label, and the score. Your search words are highlighted. **Keyword** just counts how many of your terms appear in the review, so that score is a whole number. **BM25** gives a decimal score, and it may add a few related terms from the top reviews. Those terms show up above the results and get highlighted too. **Full review** opens the original page when the dataset stored a link. If you change the topic or the ranking method, press **Search** again.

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

A short query like `sandra` often misses reviews that talk about the same thing with different words. After the first BM25 pass, I assume the top matches are useful and borrow words from them. This is pseudo-relevance feedback. The user does not mark any reviews as relevant.

I keep up to 5 reviews with a positive score, in that score order. If fewer than 5 match, I use the ones that did. If nothing matches, no words are added and the second pass is just the original query.

From those reviews I count every word. A word repeated in one review and a word that shows up in several of them both raise the count. This count is a raw total, not another BM25 score. I then drop words that are already in the query, stopwords such as “the”, “and”, and “was” (the full list is in `backend/feedback.py`), words shorter than 3 characters, and anything that is only digits.

Each remaining word is scored as `count * idf(t)`. The idf is the one already computed for every review of this movie, so a word that is common across the movie ranks below a word that is rare in the movie, even if both show up a lot in the 5 reviews. Ties are broken alphabetically. I keep the 5 highest.

Those words are appended to the original query, and duplicate words are removed. BM25 then runs a second time on the same model, so the idf values and review lengths stay the same. Only the query changed. A review can move up because it uses one of the new words, and a review that only matched the original words can move down. The page lists the added words and the full expanded query above the results, and it highlights both the words you typed and the words that were added. The score next to each review is this second score.

## Precision@10

I compared the two buttons on 10 searches. For each one I took the top 10 reviews from **BM25** (the second pass, with query expansion) and from **Keyword**, using the same code the site runs. A review counts as relevant only if it is actually about the topic. If a method returns fewer than 10 reviews, the empty spots count as not relevant. Precision@10 is the number of relevant reviews divided by 10.

| Movie | Topic | BM25 | Keyword |
| --- | --- | --- | --- |
| Parasite | class | 0.7 | 1.0 |
| Joker | phoenix performance | 1.0 | 1.0 |
| Mad Max: Fury Road | action scenes | 0.7 | 1.0 |
| Get Out | race | 0.9 | 1.0 |
| Whiplash | teacher | 0.8 | 1.0 |
| La La Land | ending | 0.3 | 0.3 |
| The Social Network | friendship | 0.7 | 0.6 |
| Dune | visuals | 0.6 | 1.0 |
| Black Panther | representation | 0.8 | 1.0 |
| Whiplash | drumming | 0.7 | 0.7 |
| **Average** | | **0.72** | **0.86** |

Keyword did better on this set, 0.86 against 0.72. It only returns reviews that contain the words I typed, so those reviews are usually on topic. BM25 fills the list after adding related words, and some of those words pull in reviews that are not about the topic. For Parasite and `class`, the extra words included "family", and a few family-drama reviews with no class discussion made the top 10. Keyword is worse when very few reviews contain the query. For La La Land and `ending`, only 3 reviews matched, so both methods scored 0.3. Friendship was the one topic where BM25 was higher, 0.7 against 0.6, because the added word "betrayal" found another review about the relationship. These labels are my own reading of the critic blurbs, so a different reader could mark a borderline review the other way.
