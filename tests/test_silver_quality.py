import pandas as pd
import pytest

from src.quality.silver_checks import run_checks


def test_clean_silver_passes(silver):
    assert run_checks(silver) == {}


def test_detects_nulls(silver):
    silver.loc[0, "points"] = None
    assert "check_not_null" in run_checks(silver)


def test_detects_duplicates(silver):
    dirty = pd.concat([silver, silver.iloc[[0]]])
    assert "check_unique_team_game" in run_checks(dirty)


def test_detects_bad_result(silver):
    silver.loc[0, "result"] = "T"
    assert "check_result_values" in run_checks(silver)


def test_detects_game_with_one_team(silver):
    assert "check_two_teams_per_game" in run_checks(silver.drop(index=1))


def test_detects_two_winners(silver):
    silver.loc[1, "is_win"] = 1
    assert "check_one_winner_per_game" in run_checks(silver)


def test_detects_winner_with_fewer_points(silver):
    silver.loc[0, "points"] = 80
    assert "check_winner_scored_more" in run_checks(silver)


@pytest.mark.db
def test_silver_table_in_database():
    """Roda as mesmas checagens na tabela real. Pulado se o banco não responder."""
    from sqlalchemy.exc import OperationalError

    from src.database.connection import get_engine

    try:
        df = pd.read_sql("SELECT * FROM silver_team_games", get_engine())
    except (OperationalError, RuntimeError) as exc:
        pytest.skip(f"banco indisponível: {exc}")
    assert len(df) > 0
    assert run_checks(df) == {}
