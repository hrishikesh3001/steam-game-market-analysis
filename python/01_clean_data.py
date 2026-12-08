"""Clean raw Steam games.csv into analysis-ready files in data/processed/."""
import csv
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]   # repo root, wherever the script is run from
RAW_CSV = ROOT / "data" / "raw" / "games.csv"
OUT = ROOT / "data" / "processed"

# Scope decisions, documented in the README
MIN_REVIEWS = 20
YEAR_MIN, YEAR_MAX = 2014, 2025

USE = ["AppID", "Name", "Release date", "Estimated owners", "Peak CCU", "Price",
       "Positive", "Negative", "Metacritic score", "Average playtime forever",
       "Developers", "Publishers", "Categories", "Genres", "Tags"]

LABELS = {"Indie", "Free To Play", "Early Access", "Episodic"}
CONTENT = {"Violent", "Gore", "Nudity", "Sexual Content"}
SOFTWARE = {"Utilities", "Design & Illustration", "Animation & Modeling", "Education",
            "Video Production", "Game Development", "Audio Production",
            "Software Training", "Photo Editing", "Web Publishing", "Accounting"}
MEDIA = {"360 Video", "Documentary", "Movie", "Short", "Tutorial"}


def load_raw():
    # The raw header merges "Discount" and "DLC count" (39 names, 40 fields per row)
    with RAW_CSV.open("r", encoding="utf-8", newline="") as f:
        header = next(csv.reader(f))
    cols = header[:7] + ["Discount", "DLC count"] + header[8:]
    assert len(cols) == 40, len(cols)
    # only truly empty cells count as missing; "None" or "NA" can be real text
    return pd.read_csv(RAW_CSV, names=cols, header=0, usecols=USE, low_memory=False,
                    keep_default_na=False, na_values=[""])


def genre_type(g):
    if g in LABELS: return "label"
    if g in CONTENT: return "content"
    if g in SOFTWARE: return "software"
    if g in MEDIA: return "media"
    return "genre"


def build_genres(df):
    # One row per game-genre pair; a game with 3 genres appears 3 times
    g = (df[["AppID", "Genres"]].dropna()
         .assign(Genre=lambda d: d["Genres"].str.split(","))
         .explode("Genre")[["AppID", "Genre"]])
    g["Genre"] = g["Genre"].str.strip()
    g["genre_type"] = g["Genre"].map(genre_type)
    return g


def add_fields(df, genres):
    df["release_dt"] = pd.to_datetime(df["Release date"], format="mixed", errors="coerce")
    df["release_year"] = df["release_dt"].dt.year
    df["release_month"] = df["release_dt"].dt.month

    # Owner buckets like "20000 - 50000" -> min, max, midpoint (a rough estimate)
    own = df["Estimated owners"].str.split(" - ", expand=True).astype("int64")
    df["owners_min"], df["owners_max"] = own[0], own[1]
    df["owners_mid"] = (df["owners_min"] + df["owners_max"]) / 2
    df["has_owner_data"] = df["owners_max"] > 0   # "0 - 0" means no data, not zero players

    df["is_free"] = df["Price"] == 0
    df["total_reviews"] = df["Positive"] + df["Negative"]
    df["positive_share"] = (df["Positive"] / df["total_reviews"]).where(df["total_reviews"] >= MIN_REVIEWS)

    # Stubs: no developer, publisher or genre, and no reviews or owners
    df["is_stub"] = df[["Developers", "Publishers", "Genres"]].isna().all(axis=1)
    non_game = genres.groupby("AppID")["genre_type"].apply(lambda s: s.isin({"software", "media"}).all())
    df["is_non_game"] = df["AppID"].isin(non_game[non_game].index)

    # Flag instead of dropping, so each analysis picks the rows it needs
    df["in_scope"] = df["release_year"].between(YEAR_MIN, YEAR_MAX) & ~df["is_non_game"] & ~df["is_stub"]
    return df


def main():
    df = load_raw()
    genres = build_genres(df)
    df = add_fields(df, genres)

    OUT.mkdir(parents=True, exist_ok=True)
    df.drop(columns=["Tags", "Categories"]).to_csv(OUT / "games_clean.csv", index=False)
    genres.to_csv(OUT / "game_genres.csv", index=False)

    print("Rows:", len(df), "| in scope:", int(df["in_scope"].sum()))
    print("Rows with positive_share:", int(df["positive_share"].notna().sum()))


if __name__ == "__main__":
    main()