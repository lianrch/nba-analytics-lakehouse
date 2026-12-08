import pandas as pd
from nba_api.stats.static import teams

from src.utils.paths import raw_path

OUTPUT_FILE = "nba_teams.csv"


def extract_teams() -> pd.DataFrame:
    return pd.DataFrame(teams.get_teams())


def main():
    df = extract_teams()
    output = raw_path(OUTPUT_FILE)
    df.to_csv(output, index=False)
    print(f"{len(df)} times salvos em {output}")


if __name__ == "__main__":
    main()
