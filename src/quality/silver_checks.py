"""Checagens de qualidade da silver_team_games.

Rode com `python -m src.quality.silver_checks`. Sai com código 1 se alguma falhar,
para dar para usar como etapa do pipeline antes de montar a gold.
"""
import sys

import pandas as pd

from src.database.connection import get_engine

TABLE = "silver_team_games"
NOT_NULL = ["game_id", "season_id", "team_id", "game_date", "result", "points"]


def check_not_null(df: pd.DataFrame) -> list[str]:
    return [f"{col}: {n} nulos" for col, n in df[NOT_NULL].isna().sum().items() if n > 0]


def check_unique_team_game(df: pd.DataFrame) -> list[str]:
    dup = df.duplicated(["game_id", "team_id"]).sum()
    return [f"{dup} linhas duplicadas em (game_id, team_id)"] if dup else []


def check_result_values(df: pd.DataFrame) -> list[str]:
    bad = sorted(set(df["result"].dropna()) - {"W", "L"})
    return [f"valores inesperados em result: {bad}"] if bad else []


def check_two_teams_per_game(df: pd.DataFrame) -> list[str]:
    teams = df.groupby("game_id")["team_id"].nunique()
    bad = teams[teams != 2]
    return [f"{len(bad)} jogos sem exatamente 2 times (ex.: {list(bad.index[:5])})"] if len(bad) else []


def check_one_winner_per_game(df: pd.DataFrame) -> list[str]:
    winners = df.groupby("game_id")["is_win"].sum()
    bad = winners[winners != 1]
    return [f"{len(bad)} jogos sem exatamente 1 vencedor (ex.: {list(bad.index[:5])})"] if len(bad) else []


def check_winner_scored_more(df: pd.DataFrame) -> list[str]:
    pts = df.pivot_table(index="game_id", columns="is_win", values="points", aggfunc="max")
    if not {0, 1} <= set(pts.columns):
        return []
    bad = pts[pts[1] <= pts[0]]
    return [f"{len(bad)} jogos em que o vencedor não fez mais pontos"] if len(bad) else []


CHECKS = [
    check_not_null,
    check_unique_team_game,
    check_result_values,
    check_two_teams_per_game,
    check_one_winner_per_game,
    check_winner_scored_more,
]


def run_checks(df: pd.DataFrame) -> dict[str, list[str]]:
    """Roda todas as checagens; devolve só as que falharam, com as mensagens."""
    results = {check.__name__: check(df) for check in CHECKS}
    return {name: errors for name, errors in results.items() if errors}


def main():
    df = pd.read_sql(f"SELECT * FROM {TABLE}", get_engine())
    print(f"Checando {TABLE} ({len(df)} registros)...")

    failures = run_checks(df)
    for check in CHECKS:
        status = "FALHOU" if check.__name__ in failures else "ok"
        print(f"  [{status}] {check.__name__}")
        for msg in failures.get(check.__name__, []):
            print(f"      {msg}")

    if failures:
        sys.exit(1)
    print("Todas as checagens passaram.")


if __name__ == "__main__":
    main()
