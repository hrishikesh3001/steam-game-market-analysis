# Steam Game Market Analysis: What Makes a Game Sell?

Thousands of games come out on Steam every year and most of them sell very little. This project looks at price, release timing, genre and indie versus big-studio status to see what goes with more owners and better reviews, and which genres are already crowded. I'm using Python, MySQL, Excel and Power BI.

## Data

The data is the [Steam Games Dataset](https://www.kaggle.com/datasets/fronkongames/steam-games-dataset) by Martin Bustos on Kaggle. I downloaded it on Dec 6, 2026, and it has 125,855 games. The raw files are too big for GitHub, so they aren't in this repo. To reproduce my work, download `games.csv` from Kaggle and put it in `data/raw/`. I haven't used `games.json`.

## How the repo is organised

- `data/raw/` holds the original download, which I never edit.
- `data/processed/` holds the cleaned files that the later steps use.
- `python/` has the profiling notebook and the cleaning script.
- `sql/`, `excel/`, `powerbi/` and `presentation/` fill up in the coming days.

To rebuild the cleaned files from the raw CSV, run `python python/01_clean_data.py` from the repo root. It needs pandas.

## What I found and decided in the data

- **Broken header.** In `games.csv` two column names are merged into one ("DiscountDLC count"), so the header has 39 columns while every row has 40. Loading it normally shifts the first eight columns without any error. I load it with my own 40 column names instead.
- **Years.** I use 2014 to 2025. Before 2014 there are fewer than 500 releases a year, and the data stops around March 2026, so 2026 is a partial year.
- **Owners.** Steam only gives ranges like "20000 - 50000", so I store the low end, the high end and the midpoint. These are rough estimates. "0 - 0" looks like missing data rather than zero players, so those games are left out of owner numbers only.
- **Reviews.** The positive share is only calculated for games with at least 20 reviews, because a ratio from a handful of reviews isn't reliable. 44,568 games pass that cutoff. Release counts and prices use all games in scope.
- **Games left out.** 8,290 empty store pages (no developer, publisher, genre, reviews or owners) and titles that are software or video content, not games. That leaves 111,101 games in scope.
- **Genres.** The Genres field has 33 values, but only 9 are real genres. The others are labels (Indie, Free To Play, Early Access), content warnings, software categories and video types. A game has about 2.9 genre labels on average, so genre totals count some games more than once.
- **Tags.** Not used. A third of the games have none.

## Progress log

- **Day -1 (Dec 6, 2026):** Set up the repo, `.gitignore` and folders, and moved the raw files into `data/raw/`.
- **Day 1 (Dec 6, 2026):** Profiled the data, found and fixed the header problem, parsed dates and owner ranges, built the genre table and wrote the cleaning script.
- **Day 2:** MySQL tables, loading the cleaned data, and the main analysis queries.
- **Day 3:** Statistical checks in Python and Excel pivot tables to cross-check the numbers.
- **Day 4:** Power BI dashboard.
- **Day 5:** Final checks across tools, written findings, presentation and repo cleanup.
