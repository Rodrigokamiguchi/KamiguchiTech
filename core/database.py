# -*- coding: utf-8 -*-
import os
from pathlib import Path

from sqlalchemy import create_engine, event
from sqlalchemy.engine import URL
from sqlalchemy.orm import sessionmaker


# ==========================================================
# DIRETÓRIO DE DADOS
# ==========================================================

if os.name == "nt":
    BASE_DIR = Path(
        os.environ.get(
            "LOCALAPPDATA",
            Path.home() / "AppData" / "Local"
        )
    )
else:
    BASE_DIR = (
        Path.home()
        / ".local"
        / "share"
    )

APP_DATA_DIR = BASE_DIR / "KamiguchiTechManager"

DATABASE_DIR = APP_DATA_DIR / "database"

DATABASE_DIR.mkdir(
    parents=True,
    exist_ok=True
)

DATABASE_PATH = DATABASE_DIR / "kamiguchi.db"


# ==========================================================
# CONFIGURAÇÃO DA CONEXÃO
# ==========================================================

DATABASE_URL = URL.create(
    drivername="sqlite",
    database=str(DATABASE_PATH)
)

engine = create_engine(
    DATABASE_URL,
    connect_args={
        "check_same_thread": False,
        "timeout": 30
    },
    echo=False
)


# ==========================================================
# CONFIGURAÇÃO SQLITE
# ==========================================================

@event.listens_for(engine, "connect")
def configure_sqlite(
    dbapi_connection,
    connection_record
):
    cursor = dbapi_connection.cursor()

    try:
        # Habilita chaves estrangeiras
        cursor.execute("PRAGMA foreign_keys = ON")

        # Tempo de espera em caso de bloqueio
        cursor.execute("PRAGMA busy_timeout = 30000")

        # Ativa Write-Ahead Logging
        cursor.execute("PRAGMA journal_mode = WAL")

    finally:
        cursor.close()


# ==========================================================
# SESSÕES
# ==========================================================

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    expire_on_commit=False
)


def get_session():
    """
    Retorna uma nova sessão do banco de dados.
    """

    return SessionLocal()
