import pandas as pd

from src.gold.build_season_standings import build_season_standings
from tests.conftest import team_game


def by_team(standings):
    return standings.set_index("team_abbreviation")


def test_one_row_per_team_per_season(silver):
    standings = build_season_standings(silver)
    assert len(standings) == 3
    assert not standings.duplicated(["season_id", "team_id"]).any()


def test_wins_losses_and_pct(silver):
    s = by_team(build_season_standings(silver))
    assert s.loc["AAA", ["games_played", "wins", "losses"]].tolist() == [2, 2, 0]
    assert s.loc["BBB", ["games_played", "wins", "losses"]].tolist() == [2, 1, 1]
    assert s.loc["BBB", "win_pct"] == 0.5
    assert s.loc["CCC", "win_pct"] == 0.0


def test_points_averages(silver):
    s = by_team(build_season_standings(silver))
    assert s.loc["AAA", "avg_points"] == 115.0
    assert s.loc["AAA", "avg_points_allowed"] == 95.0
    assert s.loc["AAA", "avg_point_diff"] == 20.0
    assert s.loc["CCC", "avg_points_allowed"] == 112.5  # (120 + 105) / 2


def test_rank_by_win_pct(silver):
    s = by_team(build_season_standings(silver))
    assert s["rank"].to_dict() == {"AAA": 1, "BBB": 2, "CCC": 3}


def test_ties_share_rank():
    silver = pd.DataFrame([
        team_game("001", 1, "AAA", 100, True), team_game("001", 2, "BBB", 90, False),
        team_game("002", 2, "BBB", 100, True), team_game("002", 1, "AAA", 90, False),
    ])
    s = by_team(build_season_standings(silver))
    assert s["rank"].tolist() == [1, 1]


def test_seasons_are_ranked_separately(silver):
    other = silver.assign(season_id="22024", game_id=silver["game_id"] + "x")
    standings = build_season_standings(pd.concat([silver, other]))
    assert len(standings) == 6
    assert standings.groupby("season_id")["rank"].min().tolist() == [1, 1]


def test_missing_opponent_row_still_counts_the_game(silver):
    s = by_team(build_season_standings(silver.drop(index=1)))  # sem a linha do BBB no jogo 001
    assert s.loc["AAA", "games_played"] == 2
    assert s.loc["AAA", "avg_points_allowed"] == 90.0  # só o jogo 002 tem adversário
