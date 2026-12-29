-- DuckDB version: load the cleaned sample dataset.
-- Run from the demo folder. The fixture labels are NOT AI predictions.
CREATE OR REPLACE TABLE articles AS
SELECT * FROM read_csv_auto('clean_articles.csv', header=true);

-- News coverage by industry
SELECT industry, COUNT(*) AS article_count
FROM articles GROUP BY industry ORDER BY article_count DESC;

-- Country and industry matrix
SELECT event_country, industry, COUNT(*) AS article_count
FROM articles GROUP BY event_country, industry
ORDER BY event_country, article_count DESC;

-- Sentiment composition by industry
SELECT industry, sentiment, COUNT(*) AS article_count
FROM articles GROUP BY industry, sentiment ORDER BY industry, sentiment;

-- Trends comparing 2 full seven-day windows (example dates).
WITH counts AS (
    SELECT company,
      COUNT(*) FILTER (WHERE published_date BETWEEN DATE '2026-12-04' AND DATE '2026-12-10') AS previous_7d,
      COUNT(*) FILTER (WHERE published_date BETWEEN DATE '2026-12-11' AND DATE '2026-12-17') AS latest_7d
    FROM articles GROUP BY company
)
SELECT *, ROUND(100.0*(latest_7d-previous_7d)/NULLIF(previous_7d,0),1) AS growth_pct
FROM counts ORDER BY latest_7d DESC, company;

-- The most-discussed topics
SELECT topic, COUNT(*) AS articles
FROM articles GROUP BY topic ORDER BY articles DESC;

-- Try columnar files after this learning step.
COPY articles TO 'clean_articles.parquet' (FORMAT PARQUET);
SELECT industry, COUNT(*) FROM read_parquet('clean_articles.parquet') GROUP BY industry;
