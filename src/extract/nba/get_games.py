import argparse
import os

import pandas as pd
from dotenv import load_dotenv
from nba_api.stats.endpoints import leaguegamefinder

from src.utils.paths import raw_path

load_dotenv()

NBA_LEAGUE_ID = "00"
DEFAULT_SEASON = "2025-26"
DEFAULT_SEASON_TYPE = "Regular Season"
OUTPUT_FILE = "nba_games.csv"


def extract_games(season: str, season_type: str = DEFAULT_SEASON_TYPE) -> pd.DataFrame:
    """Busca os jogos de uma temporada da NBA (uma linha por time por jogo)."""
    finder = leaguegamefinder.LeagueGameFinder(
        league_id_nullable=NBA_LEAGUE_ID,
        season_nullable=season,
        season_type_nullable=season_type,
        timeout=60,
    )
    return finder.get_data_frames()[0]


def parse_args():
    parser = argparse.ArgumentParser(description="Extrai jogos da NBA para data/raw.")
    parser.add_argument(
        "--season",
        default=os.getenv("NBA_SEASON", DEFAULT_SEASON),
        help="Temporada no formato 2025-26 (padrão: NBA_SEASON ou %(default)s)",
    )
    parser.add_argument(
        "--season-type",
        default=os.getenv("NBA_SEASON_TYPE", DEFAULT_SEASON_TYPE),
        help='"Regular Season", "Playoffs", "Pre Season" ou "All Star"',
    )
    return parser.parse_args()


def main():
    args = parse_args()
    print(f"Buscando jogos da NBA: {args.season} ({args.season_type})...")

    df = extract_games(args.season, args.season_type)
    print(f"Total de registros: {len(df)}")

    output = raw_path(OUTPUT_FILE)
    df.to_csv(output, index=False)
    print(f"Arquivo salvo em {output}")


if __name__ == "__main__":
    main()
