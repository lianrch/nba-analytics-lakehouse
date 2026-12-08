import pandas as pd

from src.database.connection import get_engine

SOURCE_TABLE = "bronze_games"
TARGET_TABLE = "silver_team_games"

COLUMNS = [
    "game_id", "game_date", "season_id", "team_id", "team_abbreviation",
    "team_name", "wl", "pts", "reb", "ast", "fg_pct", "fg3_pct",
]

RENAMES = {
    "wl": "result",
    "pts": "points",
    "reb": "rebounds",
    "ast": "assists",
}


def build_team_games(bronze: pd.DataFrame) -> pd.DataFrame:
    df = bronze.copy()
    df.columns = df.columns.str.lower()

    silver = df[COLUMNS].rename(columns=RENAMES)
    silver["game_date"] = pd.to_datetime(silver["game_date"]).dt.date
    silver["is_win"] = (silver["result"] == "W").astype(int)
    return silver


def main():
    engine = get_engine()

    print(f"Lendo {SOURCE_TABLE}...")
    bronze = pd.read_sql(f"SELECT * FROM {SOURCE_TABLE}", engine)
    print(f"Registros encontrados: {len(bronze)}")

    silver = build_team_games(bronze)
    silver.to_sql(TARGET_TABLE, engine, if_exists="replace", index=False)
    print(f"Tabela {TARGET_TABLE} criada com {len(silver)} registros!")


if __name__ == "__main__":
    main()
