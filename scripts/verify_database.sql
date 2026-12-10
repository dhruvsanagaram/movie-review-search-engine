.bail on
.headers on
.mode column

.print '\n=== 1. Tables ==='
.tables
.print '\n=== 2. Movie count (expected: 30) ==='
SELECT COUNT(*) AS total_movies FROM movies;
.print '\n=== 3. Review count (expected: at least 3000) ==='
SELECT COUNT(*) AS total_reviews FROM reviews;
.print '\n=== 4. Selected movies ==='
SELECT title, review_count FROM movies ORDER BY review_count DESC;
.print '\n=== 5. Movies with fewer than 100 reviews (expected: no rows) ==='
SELECT m.title, COUNT(r.review_id) AS total_reviews
FROM movies m LEFT JOIN reviews r ON m.movie_id = r.movie_id
GROUP BY m.movie_id HAVING COUNT(r.review_id) < 100;
.print '\n=== 6. Sentiment distribution ==='
SELECT sentiment, COUNT(*) AS total FROM reviews GROUP BY sentiment;
.print '\n=== 7. Duplicate reviews (expected: no rows) ==='
SELECT movie_id, review_text, COUNT(*) AS total
FROM reviews GROUP BY movie_id, review_text HAVING COUNT(*) > 1;
.print '\n=== 8. Invalid foreign keys (expected: no rows) ==='
PRAGMA foreign_key_check;
.print '\n=== 9. Sample reviews for the most-reviewed movie ==='
.mode line
SELECT m.title, r.critic_name, r.review_text, r.sentiment
FROM movies m JOIN reviews r ON m.movie_id = r.movie_id
WHERE m.movie_id = (SELECT movie_id FROM movies ORDER BY review_count DESC LIMIT 1)
ORDER BY r.review_id LIMIT 5;
.mode column
