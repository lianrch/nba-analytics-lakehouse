import pandas as pd

from src.database.connection import get_engine
from src.utils.paths import raw_path

INPUT_FILE = "nba_games.csv"
TABLE_NAME = "bronze_games"


def load_games(engine) -> int:
    df = pd.read_csv(raw_path(INPUT_FILE), dtype={"GAME_ID": str, "SEASON_ID": str})
    print(f"Registros encontrados: {len(df)}")
    df.columns = df.columns.str.lower()
    df.to_sql(TABLE_NAME, engine, if_exists="replace", index=False)
    return len(df)


def main():
    rows = load_games(get_engine())
    print(f"{rows} registros carregados em {TABLE_NAME}!")


if __name__ == "__main__":
    main()
