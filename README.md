# Steam Game Market Analysis: What Makes a Game Sell?

Thousands of games launch on Steam every year, yet most achieve very little traction. This project investigates how **price, release timing, genre, and studio scale (indie vs. major publishers)** relate to estimated ownership and player review scores, while identifying which genres are already overcrowded.

**Tech Stack:** Python (`pandas`, `SQLAlchemy`, `PyMySQL`) • MySQL • Excel • Power BI

---

## Dataset

- **Source:** [Steam Games Dataset](https://www.kaggle.com/datasets/fronkongames/steam-games-dataset) by Martin Bustos on Kaggle
- **Snapshot:** Downloaded on **December 6, 2026** (`125,855` total entries)
- **Note on Raw Files:** Due to GitHub file size limits, raw and processed CSVs are excluded via `.gitignore`. To reproduce the pipeline, download `games.csv` from Kaggle and place it in `data/raw/` (`games.json` is not used).

---

## Repository Structure

```text
steam-game-market-analysis/
├── data/
│   ├── raw/                 # Original Kaggle download (untouched)
│   └── processed/           # Cleaned CSVs generated for downstream analysis
├── python/
│   ├── 01_clean_data.py     # Data profiling, header repair, parsing, and cleaning script
│   └── 02_load_to_mysql.py  # Idempotent loader for the MySQL database
├── sql/
│   └── 01_schema.sql        # DDL script creating steam_market and its 3 normalized tables
├── excel/                   # Pivot tables and cross-checks (upcoming)
├── powerbi/                 # Interactive dashboard (upcoming)
└── presentation/            # Final report and slide deck (upcoming)
```

---

## How to Reproduce

### 1. Clean the Raw Data

From the repository root, run the cleaning script (requires `pandas`):

```bash
python python/01_clean_data.py
```

### 2. Set Up the MySQL Database & Load Data

1. Execute `sql/01_schema.sql` in MySQL Workbench (or CLI) to create the `steam_market` database and its three tables:
   - `games` (`app_id` primary key — core game attributes, pricing, ownership estimates, review metrics, and scope flags)
   - `genres` (`genre_id` primary key — unique genre names and classifications)
   - `game_genres` (many-to-many bridge table linking `app_id` and `genre_id`)
2. Populate the tables from the repository root (requires `sqlalchemy` and `pymysql`; prompts securely for your MySQL password at runtime):

```bash
python python/02_load_to_mysql.py
```

---

## Key Data Findings & Cleaning Decisions

- **Broken CSV Header:** In `games.csv`, two column names are merged into `"DiscountDLC count"`, leaving 39 header names for 40 data columns. Standard loading silently shifts the first eight columns, so the script explicitly assigns all 40 column names on read.
- **Analysis Window (2014–2025):** Releases prior to 2014 number fewer than 500 per year, and the dataset ends around March 2026 (making 2026 incomplete).
- **Ownership Estimates:** Steam reports ownership in buckets (e.g., `"20000 - 50000"`). The pipeline stores `owners_min`, `owners_max`, and `owners_mid` as directional estimates. Entries listed as `"0 - 0"` behave like missing records rather than true zero-player games and are excluded from ownership metrics only.
- **Review Reliability Cutoff:** `positive_share` is calculated only for games with **at least 20 reviews** (`44,568` games) to avoid noisy ratios from tiny sample sizes. Release counts and pricing analyses use all games in scope.
- **Scope Filtering:** Removed `8,290` empty store pages (missing developer, publisher, genre, reviews, and owners) as well as non-game software and video content, leaving **`111,101` games in scope**.
- **Exploded Genres:** Multi-value genre lists were exploded into a normalized `game_genres` bridge table. Out of 33 distinct values, only **9 are true game genres**; the rest are storefront labels (`Indie`, `Free To Play`, `Early Access`), content warnings, or software/video categories. Games carry an average of `2.9` labels, so genre-level aggregations overlap across titles.
- **Tags Excluded:** User tags are omitted because roughly one-third of titles have none.
- **Names.** One game has no name in the raw data; it is labelled "Unknown".
- **Studio type.** "Indie" means the publisher has 5 or fewer in-scope games; "established" means 6 or more. Title count measures volume, not company size, so a large company with few Steam titles looks indie. Games with no publisher are left out of the comparison.

---

## Progress Log

- **Day 1 (Dec 6, 2026):** Set up the repo, repaired the shifted 39/40 CSV header, parsed dates/owner ranges, exploded multi-value genres, and built `01_clean_data.py`.
- **Day 2 (Dec 7, 2026):** Created the `steam_market` schema (`games`, `genres`, `game_genres`), loaded the cleaned data via `02_load_to_mysql.py`, and started core SQL analysis queries.
- **Day 3:** Statistical checks in Python and Excel pivot tables to cross-verify SQL findings.
- **Day 4:** Power BI interactive dashboard.
- **Day 5:** Final cross-tool checks, written insights, presentation, and repo polish.
