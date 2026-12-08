import pandas as pd

from src.database.connection import get_engine

SOURCE_TABLE = "silver_team_games"
TARGET_TABLE = "gold_season_standings"

KEYS = ["season_id", "team_id"]


def add_points_allowed(team_games: pd.DataFrame) -> pd.DataFrame:
    """Pontos sofridos = pontos do adversário no mesmo jogo.

    Cada jogo tem 2 linhas (uma por time), então o total do jogo menos os pontos do
    time dá os pontos do adversário. Se faltar a linha do adversário, fica nulo.
    """
    df = team_games.copy()
    per_game = df.groupby("game_id")["points"]
    complete = per_game.transform("count") == 2
    df["points_allowed"] = (per_game.transform("sum") - df["points"]).where(complete)
    return df


def build_season_standings(team_games: pd.DataFrame) -> pd.DataFrame:
    """Classificação por temporada: uma linha por time, a partir da silver_team_games."""
    games = add_points_allowed(team_games)
    games["point_diff"] = games["points"] - games["points_allowed"]

    standings = (
        games.groupby(KEYS)
        .agg(
            team_abbreviation=("team_abbreviation", "last"),
            team_name=("team_name", "last"),
            games_played=("game_id", "nunique"),
            wins=("is_win", "sum"),
            avg_points=("points", "mean"),
            avg_points_allowed=("points_allowed", "mean"),
            avg_point_diff=("point_diff", "mean"),
        )
        .reset_index()
    )

    standings["wins"] = standings["wins"].astype(int)
    standings["losses"] = standings["games_played"] - standings["wins"]
    standings["win_pct"] = (standings["wins"] / standings["games_played"]).round(3)
    for col in ["avg_points", "avg_points_allowed", "avg_point_diff"]:
        standings[col] = standings[col].round(1)

    # Empate em win_pct divide a mesma posição (1, 2, 2, 4...).
    standings["rank"] = (
        standings.groupby("season_id")["win_pct"].rank(method="min", ascending=False).astype(int)
    )

    columns = [
        "season_id", "rank", "team_id", "team_abbreviation", "team_name",
        "games_played", "wins", "losses", "win_pct",
        "avg_points", "avg_points_allowed", "avg_point_diff",
    ]
    return standings[columns].sort_values(["season_id", "rank", "team_abbreviation"]).reset_index(drop=True)


def main():
    engine = get_engine()

    print(f"Lendo {SOURCE_TABLE}...")
    silver = pd.read_sql(f"SELECT * FROM {SOURCE_TABLE}", engine)
    print(f"Registros encontrados: {len(silver)}")

    gold = build_season_standings(silver)
    gold.to_sql(TARGET_TABLE, engine, if_exists="replace", index=False)
    print(f"Tabela {TARGET_TABLE} criada com {len(gold)} registros!")


if __name__ == "__main__":
    main()
