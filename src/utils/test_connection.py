from sqlalchemy import text

from src.database.connection import get_engine


def main():
    with get_engine().connect() as conn:
        conn.execute(text("SELECT 1"))
    print("Conexão realizada com sucesso!")


if __name__ == "__main__":
    main()
