# NBA Analytics Lakehouse

Projeto de Engenharia de Dados focado em analytics da NBA.

## Stack

- Python
- PostgreSQL
- Docker
- SQLAlchemy
- NBA API
- Git/GitHub

## Arquitetura

NBA API
↓
Raw Layer (CSV)
↓
Bronze Layer (PostgreSQL)
↓
Silver Layer (PostgreSQL)
↓
Gold Layer (em construção)

## Status

- [x] Infraestrutura Docker
- [x] PostgreSQL
- [x] Conexão SQLAlchemy
- [x] Ingestão de Times NBA
- [x] Ingestão de Jogos
- [x] Silver: jogos por time
- [ ] Ingestão de Jogadores
- [ ] Airflow
- [ ] AWS S3
- [ ] Dashboard

## Como rodar

Pré-requisitos: Python 3.11+ e Docker.

```bash
# 1. Banco
docker compose -f docker/docker-compose.yml up -d

# 2. Ambiente Python
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 3. Variáveis de ambiente
cp .env.example .env

# 4. Pipeline (sempre a partir da raiz do repositório)
python -m src.utils.test_connection
python -m src.extract.nba.get_teams
python -m src.extract.nba.get_games --season 2025-26
python -m src.load.load_teams
python -m src.load.load_games
python -m src.transform.transform_team_games
```

A extração de jogos usa só a NBA (`league_id=00`) e uma temporada por vez, para não bater
no limite de linhas do LeagueGameFinder. A temporada padrão vem de `NBA_SEASON` no `.env`.
Os CSVs ficam em `data/raw/`, que é criada automaticamente e fica fora do Git.

