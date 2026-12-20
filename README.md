# ListenBrainz Listening Pipeline

An end-to-end data pipeline that extracts a public user's listening history from the ListenBrainz API, cleans it, models it as a star schema in DuckDB, and runs analytical SQL queries on it.

## Architecture

```
ListenBrainz API  →  data/raw/*.json  →  data/clean/listens.parquet  →  data/listenbrainz.duckdb
   (extract)          (raw pages)          (one clean table)              (fact_listens + dim_track)
```

| Step | Script | What it does |
|------|--------|--------------|
| 1. Extract | `extract.py` | Pages through the API with `max_ts` (100 listens per call), with retries on timeouts, and saves every raw JSON page. |
| 2. Transform | `transform.py` | Flattens the JSON, converts timestamps to UTC, removes duplicate listens, profiles missing values, and writes a typed Parquet file. |
| 3. Load | `load.py` | Builds a star schema in DuckDB and checks key uniqueness and orphan rows. |
| 4. Queries | `queries.py` | Runs three analytical queries on the model. |

## Data model

- **`fact_listens`**: one row per listen (grain). Columns: `listened_at`, `recording_msid`, `user_name`.
- **`dim_track`**: one row per track. Primary key: `recording_msid`. Columns: track, artist, release, MusicBrainz ids.

**Data quality checks in `load.py`:**
- `dim_track` key is unique: the same track appeared with different capitalisations (e.g. "Yet to Come" / "Yet To Come"), which created duplicate keys. Fixed by grouping on `recording_msid`.
- No orphan listens: an anti-join between the fact and the dimension returns 0 rows.

## How to run

Requires [uv](https://docs.astral.sh/uv/).

```
uv sync
uv run pipeline.py
```

This rebuilds everything from scratch: extraction, cleaning, loading and queries.

## Results

Dataset: <98,770> listens and 645 distinct tracks for user `luv7bangtann`.

### 1. Top 10 most played tracks

| # | Track | Artist | Listens |
|--:|-------|--------|--------:|
| 1 | Swim | BTS | 3,755 |
| 2 | Hooligan | BTS | 2,694 |
| 3 | they don’t know ’bout us | BTS | 2,488 |
| 4 | Come Over | BTS | 2,383 |
| 5 | NORMAL | BTS | 2,345 |
| 6 | No. 29 | BTS | 2,079 |
| 7 | 2.0 | BTS | 1,993 |
| 8 | Aliens | BTS | 1,972 |
| 9 | Please | BTS | 1,959 |
| 10 | Into the Sun | BTS | 1,953 |

### 2. Listens per hour of day (UTC)

| Hour | Listens |
|-----:|--------:|
| 0 | 4,004 |
| 1 | 3,924 |
| 2 | 3,810 |
| 3 | 3,940 |
| 4 | 4,070 |
| 5 | 4,109 |
| 6 | 3,987 |
| 7 | 3,918 |
| 8 | 3,725 |
| 9 | 3,779 |
| 10 | <...> |
| 11 | <...> |
| 12 | <...> |
| 13 | <...> |
| 14 | 4,509 |
| 15 | 4,460 |
| 16 | 4,380 |
| 17 | 4,333 |
| 18 | 4,380 |
| 19 | 4,533 |
| 20 | 4,559 |
| 21 | 4,272 |
| 22 | 4,128 |
| 23 | 4,038 |

The distribution is almost flat: about 4,000 listens in every hour, with no night-time drop.

### 3. Top 10 days by number of listens

| Day | Listens |
|-----|--------:|
| 2026-07-12 | 1,191 |
| 2026-07-18 | 1,149 |
| 2026-07-19 | 1,147 |
| 2026-07-11 | 1,146 |
| 2026-07-20 | 1,106 |
| 2026-07-15 | 1,086 |
| 2026-06-30 | 1,085 |
| 2026-07-09 | 1,074 |
| 2026-07-07 | 1,072 |
| 2026-07-05 | 1,071 |

The busiest day has 1,189 listens, i.e. one listen every 73 seconds for 24 hours. With tracks of about 3 minutes, a person listening non-stop could reach about 480 listens a day. Combined with the flat hourly profile, this suggests the listens are largely automated rather than real human listening.

## Known limitations

- Full reload only: each extraction downloads the whole history again and adds new raw files (deduplicated in the transform step).
- The username is hard-coded in `extract.py`.
- No orchestration or scheduling.

## Tech stack

Python, requests, PyArrow (Parquet), DuckDB, uv.