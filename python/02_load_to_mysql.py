"""Load cleaned Steam CSVs into the steam_market MySQL database."""
import getpass
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

ROOT = Path(__file__).resolve().parents[1]
PROC = ROOT / "data" / "processed"

password = getpass.getpass("MySQL root password: ")
url = URL.create(
    "mysql+pymysql",
    username="root",
    password=password,
    host="localhost",
    port=3306,
    database="steam_market",
    query={"charset": "utf8mb4"},
)
engine = create_engine(url)

rename_map = {
    "AppID": "app_id",
    "Name": "name",
    "Peak CCU": "peak_ccu",
    "Price": "price",
    "Metacritic score": "metacritic_score",
    "Positive": "positive",
    "Negative": "negative",
    "Average playtime forever": "avg_playtime_forever",
    "Developers": "developers",
    "Publishers": "publishers",
}
game_cols = [
    "app_id", "name", "release_dt", "release_year", "release_month",
    "price", "is_free", "owners_min", "owners_max", "owners_mid",
    "has_owner_data", "peak_ccu", "metacritic_score", "positive",
    "negative", "total_reviews", "positive_share", "avg_playtime_forever",
    "developers", "publishers", "is_stub", "is_non_game", "in_scope",
]

games = pd.read_csv(PROC / "games_clean.csv", parse_dates=["release_dt"])
games = games.rename(columns=rename_map)[game_cols]
games["release_dt"] = games["release_dt"].dt.date

# Prevent IntegrityError (1048): Column 'name' cannot be null
games["name"] = games["name"].fillna("Unknown").astype(str).str.strip()
games.loc[games["name"] == "", "name"] = "Unknown"

games = games.astype(object).where(pd.notna(games), None)

gg = pd.read_csv(PROC / "game_genres.csv")

with engine.begin() as conn:
    conn.execute(text("SET FOREIGN_KEY_CHECKS = 0"))
    for table in ["game_genres", "genres", "games"]:
        conn.execute(text(f"TRUNCATE TABLE {table}"))
    conn.execute(text("SET FOREIGN_KEY_CHECKS = 1"))

games.to_sql("games", engine, if_exists="append", index=False, chunksize=250, method="multi")

genre_dim = (
    gg[["Genre", "genre_type"]]
    .drop_duplicates()
    .rename(columns={"Genre": "genre_name"})
)
genre_dim.to_sql("genres", engine, if_exists="append", index=False)

genre_ids = pd.read_sql("SELECT genre_id, genre_name FROM genres", engine)
bridge = (
    gg.merge(genre_ids, left_on="Genre", right_on="genre_name")[["AppID", "genre_id"]]
    .rename(columns={"AppID": "app_id"})
)
bridge.to_sql("game_genres", engine, if_exists="append", index=False, chunksize=2000, method="multi")

checks = {
    "games": "SELECT COUNT(*) FROM games",
    "in_scope games": "SELECT SUM(in_scope) FROM games",
    "games with positive_share": "SELECT COUNT(positive_share) FROM games",
    "genres": "SELECT COUNT(*) FROM genres",
    "game_genres pairs": "SELECT COUNT(*) FROM game_genres",
}

with engine.connect() as conn:
    for label, query in checks.items():
        print(f"{label}: {conn.execute(text(query)).scalar()}")