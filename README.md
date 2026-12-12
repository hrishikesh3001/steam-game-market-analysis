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

## Project Steps

- [x] **Step 1: Project setup.** Created the repo, folder structure and `.gitignore`, and kept the raw Kaggle files untouched in `data/raw/`.
- [x] **Step 2: Profile and clean the data.** Checked the raw file before loading it and found the CSV header had 39 columns while every row had 40, which silently shifts values. Fixed it with explicit column names, parsed dates and owner ranges, set the scope rules, split genres into a separate table, and wrote `python/01_clean_data.py` so the cleaning can be re-run from the raw file.
- [x] **Step 3: Design the database and load the data.** Wrote the `steam_market` schema (`games`, `genres`, `game_genres`) in `sql/01_schema.sql` and loaded the cleaned data with `python/02_load_to_mysql.py`. Row counts in MySQL match the Python counts.
- [x] **Step 4: Define metrics and write the analysis queries.** Built the `v_games` view in `sql/02_views.sql` with the studio type rule and price bands, then wrote queries on release timing, price, genre saturation and indie vs established publishers in `sql/03_analysis_queries.sql`.
- [x] **Step 5: Export the modelled data** for Excel and Power BI.
- [x] **Step 6: Statistical checks in Python.** Distributions and correlations, plus a re-run of the price, genre and studio comparisons on a single group of release years to rule out an age effect.
- [x] **Step 7: Excel cross-check.** Pivot tables in `excel/steam_kpi_check.xlsx` that rebuild the key SQL figures from the same data.
- [x] **Step 8: Power BI dashboard.** Five pages with year, genre and price band slicers.
- [x] **Step 9: Findings and presentation.** Written insights, limitations and the final deck.
- [x] **Step 10: Final checks and repo cleanup.** Compare numbers across SQL, Excel and Power BI, and finish the documentation.
