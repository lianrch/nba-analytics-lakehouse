import pandas as pd
import pytest


def team_game(game_id, team_id, abbr, points, is_win, season_id="22025"):
    return {
        "game_id": game_id,
        "game_date": pd.Timestamp("2025-10-21").date(),
        "season_id": season_id,
        "team_id": team_id,
        "team_abbreviation": abbr,
        "team_name": f"Time {abbr}",
        "result": "W" if is_win else "L",
        "points": points,
        "rebounds": 40,
        "assists": 25,
        "fg_pct": 0.45,
        "fg3_pct": 0.35,
        "is_win": int(is_win),
    }


@pytest.fixture
def silver():
    """3 times, 3 jogos: AAA vence os dois, BBB vence um, CCC perde os dois."""
    rows = [
        team_game("001", 1, "AAA", 110, True), team_game("001", 2, "BBB", 100, False),
        team_game("002", 1, "AAA", 120, True), team_game("002", 3, "CCC", 90, False),
        team_game("003", 2, "BBB", 105, True), team_game("003", 3, "CCC", 95, False),
    ]
    return pd.DataFrame(rows)
