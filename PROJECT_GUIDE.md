# Global News Intelligence Demo: Project Guide

![Architecture of the implemented offline demo and separate live ingestion example](architecture.svg)

## What this project is

This repository demonstrates a **news data engineering pipeline**. It takes fictional article records, validates and deduplicates them, attaches prewritten labels, and calculates coverage metrics. It also contains a separate example of how live news responses could be saved. The executable demo is offline: its articles, companies, publishers, and sentiment labels are synthetic. It does not run AI models or produce real news intelligence.

The main question the demo answers is: **How many unique articles mention each industry, country, company, topic, or sentiment, and how does company coverage change between two seven-day periods?**

## Architecture and data flow

The diagram above shows two distinct paths:

1. **Implemented offline path:** `create_demo.py` creates `raw_articles.csv` and `demo_annotations.csv`. `analyze_demo.py` reads both, validates each raw row, canonicalizes its URL, removes repeated URLs, joins the matching synthetic annotation, writes cleaned and rejected CSVs, loads clean rows into an in-memory SQLite table, and writes `metrics.json` from SQL queries.
2. **Separate live-ingestion example:** `live_ingestion_example.py` can call GNews, NewsAPI, or an RSS URL when credentials or a feed URL are present. It saves each response and metadata under `data/bronze/`. No code currently parses those saved responses into `raw_articles.csv`, and this path is not part of the offline run.

`analytics.sql` is a **DuckDB query script** for exploring `clean_articles.csv` and optionally writing Parquet. It is not called by `analyze_demo.py`. `main.py` is only a hello-world entry point.

The research report proposes a broader **Bronze → Silver → Gold** design. In this repository, the raw CSV roughly represents Bronze input, the cleaned CSV represents Silver output, and `metrics.json` represents Gold-style aggregates. These are teaching analogies: there is no complete medallion platform, persistent analytical database, scheduler, dashboard, or production pipeline here.

## Every project file

| File | Purpose |
|---|---|
| `create_demo.py` | Builds 40 unique fictional articles and their preassigned labels; adds 10 tracking-URL duplicates and 2 malformed rows; writes the two input CSVs. |
| `raw_articles.csv` | Generated input: 52 raw records with provider, publisher, publisher country, timestamp, title, description, and URL. |
| `demo_annotations.csv` | Generated lookup: 40 labels keyed by article URL, including event country, industry, company, topic, and sentiment. `label_origin` is `synthetic_fixture`. |
| `analyze_demo.py` | Runs the offline ETL and SQLite analysis; writes clean, rejected, and metric outputs. |
| `clean_articles.csv` | Generated output: 40 retained article rows plus the annotation fields and `published_date`. |
| `rejected_articles.csv` | Generated output: 2 invalid rows with `reject_reason` (missing title and invalid timestamp). The 10 valid duplicate rows are counted but not saved here. |
| `metrics.json` | Generated output: record reconciliation, duplicate rate, industry/country/sentiment/topic counts, and company trends. |
| `analytics.sql` | Optional DuckDB examples: load the cleaned CSV, group by dimensions, compare periods, and export/query Parquet. Requires DuckDB; the Python analysis uses SQLite instead. |
| `live_ingestion_example.py` | Optional prototype connectors for GNews, NewsAPI, and RSS. Saves untouched JSON/XML responses and a metadata sidecar per run under `data/bronze/`. Requires network access; GNews/NewsAPI need keys, RSS needs a feed URL; `requests` is not declared in `pyproject.toml`. |
| `main.py` | Placeholder entry point that prints `Hello from gni-demo!`; it does not start the ETL. |
| `pyproject.toml` | Python project metadata (`gni-demo`, version `0.1.0`, Python `>=3.13`). Declares no dependencies. |
| `.python-version` | Selects Python 3.13 for tools that honor this file. |
| `.gitignore` | Ignores Python caches, build products, and `.venv`. |
| `README.md` | Long technical research and implementation report. |
| `Global_News_Intelligence_Research_Report.md` | A second copy of the same research report; its contents currently match `README.md`. |
| `architecture.svg` | Viewable architecture image for this guide. |
| `PROJECT_GUIDE.md` | This repository-level explanation. |

The local `.venv/` and `.git/` directories are environment and version-control metadata, not project pipeline stages.

## How the offline pipeline works

### 1. Generate fixtures

`create_demo.py` has an in-code list of 40 article scenarios dated **4–17 December 2026**. For each one it creates a raw article and a separate annotation. It then copies 10 articles with `utm_source=demo` added to the URL to test deduplication. Finally, it creates one row with an empty title and one with `published_at=unknown` to test rejection.

### 2. Validate and deduplicate

`analyze_demo.py` requires a nonempty title, a parseable timestamp with a timezone, and an HTTP(S) URL with a host. Its `canonicalize()` function lowercases the URL scheme and host, removes the fragment and tracking parameters (`utm_*`, `fbclid`, `gclid`), and keeps other query parameters. A set of canonical URLs identifies duplicates. Each valid unique row is joined to its annotation by URL. The code expects every retained URL to have an annotation; a missing label would stop the script with a lookup error.

### 3. Save rows and calculate metrics

The script writes 40 clean rows and 2 rejected rows, checks that **52 raw = 40 clean + 10 duplicate + 2 rejected**, then inserts the clean rows into an **in-memory SQLite database**. SQL `GROUP BY` queries calculate coverage counts. A SQL query compares company mentions in **4–10 December** with **11–17 December 2026**. Its growth formula is `100 × (latest − previous) / previous`; `NULLIF` yields no percentage when the previous count is zero. The final results are saved as `metrics.json`.

Current measured output: Technology has 14 articles, India has 10 event-country articles, positive sentiment has 17 articles, and Aster Compute has 7 latest-week articles versus 2 in the previous week. These values describe the fixture only.

## Technology, languages, and concepts

| Area | Used in this repository | Meaning here |
|---|---|---|
| Language | Python 3.13 | Fixture creation, validation, transformation, file output, and API prototype. |
| Built-in Python libraries | `csv`, `json`, `sqlite3`, `datetime`, `pathlib`, `urllib.parse`, `uuid`, `os` | CSV/JSON handling, local SQL queries, dates, paths, URL cleanup, IDs, and environment variables. |
| Query language | SQL | SQLite queries inside `analyze_demo.py`; DuckDB dialect in `analytics.sql`. |
| File formats | CSV, JSON, XML (example input), optional Parquet | CSV inputs/outputs; JSON metrics and potential API responses; RSS XML; proposed columnar export. |
| External library | `requests` in `live_ingestion_example.py` | HTTP calls for optional live collection; must be installed separately because the project declares no dependencies. |
| Storage | Local filesystem and temporary in-memory SQLite | No persistent database is created by the offline run. |
| Frameworks | None implemented | The report discusses Pandas, DuckDB, Airflow, Streamlit, spaCy, Gemini, PySpark, and others as future choices. They are not running in this demo. |
| ETL | Extract, transform, load | Read raw CSV; validate, normalize URL, deduplicate, and join labels; write clean CSV and load an in-memory SQL table. |
| Data quality | Validation, rejection, reconciliation | Malformed rows go to a reject file, and the script asserts that output counts account for all input rows. |
| Deduplication | Canonical URL matching | Removes repeated records after stripping common tracking parameters. It does not cluster different articles about the same event. |
| Analytics | Aggregation and time-window comparison | Counts articles by dimensions and calculates company mention growth across two fixed weeks. |
| Data provenance | `provider`, `label_origin`, and reject reason | Shows mock source names and that annotations came from fixtures. Full lineage and model provenance remain proposed work. |

**Country fields mean different things:** `source_country` is the mock publisher's location; `event_country` is where the labeled event is set. The country metric uses `event_country`.

**Sentiment is preassigned data:** No classifier, large language model, or accuracy evaluation runs. The report's AI enrichment, summaries, and dashboard are design ideas.

## Run it locally

From the repository folder, with Python 3.13 available:

```powershell
python create_demo.py
python analyze_demo.py
```

The first command rewrites `raw_articles.csv` and `demo_annotations.csv`. The second rewrites `clean_articles.csv`, `rejected_articles.csv`, and `metrics.json`, and prints the metrics. The offline path needs no API key, network, or third-party package. To view the optional SQL examples, use DuckDB separately with `analytics.sql`; those queries are not part of the two-command pipeline.

For optional live collection, install `requests`, set one or more of `GNEWS_API_KEY`, `NEWSAPI_KEY`, and `NEWS_RSS_URL`, then run `python live_ingestion_example.py`. This only saves provider responses to `data/bronze/`. Provider access and allowed usage must be checked before running it.

## Current boundaries and next implementation step

The key missing connection is **normalization from saved live JSON/XML responses into the common article schema**. To turn the prototype into a live pipeline, add a parser for each provider, preserve source and run metadata, and feed normalized records into validation and deduplication. Replace fixture annotations with a tested enrichment step or explicitly labeled human review. The report contains the larger architecture, data model, and proposed roadmap; this guide describes what the repository currently executes.
