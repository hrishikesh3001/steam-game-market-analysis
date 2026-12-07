"""Load the cleaned CSVs into the steam_market MySQL database (tables made by sql/01_schema.sql)."""
import getpass
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

ROOT = Path(__file__).resolve().parents[1]
PROC = ROOT / "data" / "processed"

# Ask for the password at run time so it never ends up in a file or in git
password = getpass.getpass("MySQL root password: ")
engine = create_engine(URL.create(
    "mysql+pymysql", username="root", password=password,
    host="localhost", port=3306, database="steam_market", query={"charset": "utf8mb4"},
))

# Same names and order as the games table
rename = {"AppID": "app_id", "Name": "name", "Peak CCU": "peak_ccu", "Price": "price",
          "Metacritic score": "metacritic_score", "Positive": "positive", "Negative": "negative",
          "Average playtime forever": "avg_playtime_forever",
          "Developers": "developers", "Publishers": "publishers"}
cols = ["app_id", "name", "release_dt", "release_year", "release_month", "price", "is_free",
        "owners_min", "owners_max", "owners_mid", "has_owner_data", "peak_ccu",
        "metacritic_score", "positive", "negative", "total_reviews", "positive_share",
        "avg_playtime_forever", "developers", "publishers", "is_stub", "is_non_game", "in_scope"]

games = pd.read_csv(PROC / "games_clean.csv", parse_dates=["release_dt"]).rename(columns=rename)[cols]
games["release_dt"] = games["release_dt"].dt.date   # plain date for the DATE column

gg = pd.read_csv(PROC / "game_genres.csv")

# Empty the tables first so the script can be re-run without duplicates
with engine.begin() as conn:
    conn.execute(text("set foreign_key_checks = 0"))
    for t in ["game_genres", "genres", "games"]:
        conn.execute(text(f"truncate table {t}"))
    conn.execute(text("set foreign_key_checks = 1"))

# NaN becomes a real NULL here, which is what positive_share needs
games.to_sql("games", engine, if_exists="append", index=False, chunksize=2000, method="multi")

# Genre names go in once; then look up their ids to build the bridge table
genre_dim = gg[["Genre", "genre_type"]].drop_duplicates().rename(columns={"Genre": "genre_name"})
genre_dim.to_sql("genres", engine, if_exists="append", index=False)
ids = pd.read_sql("select genre_id, genre_name from genres", engine)
bridge = (gg.merge(ids, left_on="Genre", right_on="genre_name")
            [["AppID", "genre_id"]].rename(columns={"AppID": "app_id"}))
bridge.to_sql("game_genres", engine, if_exists="append", index=False, chunksize=5000, method="multi")

# check the row counts
checks = {
    "games": "select count(*) from games",
    "in_scope games": "select sum(in_scope) from games",
    "games with positive_share": "select count(positive_share) from games",
    "genres": "select count(*) from genres",
    "game_genres pairs": "select count(*) from game_genres",
}
with engine.connect() as conn:
    for label, q in checks.items():
        print(f"{label}: {conn.execute(text(q)).scalar()}")