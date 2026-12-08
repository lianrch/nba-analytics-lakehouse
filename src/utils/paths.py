from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = PROJECT_ROOT / "data" / "raw"


def raw_path(filename: str) -> Path:
    """Caminho de um arquivo em data/raw, criando a pasta se não existir."""
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    return RAW_DIR / filename
