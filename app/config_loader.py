import os
from pathlib import Path

from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent.parent


def _database_uri_from_values(db_host: str, db_port: str, db_name: str, db_user: str, db_password: str) -> str:
    return f"postgresql+psycopg2://{db_user}:{db_password}@{db_host}:{db_port}/{db_name}"


def load_db_settings() -> dict:
    # Verificar si INLOCAL existe como variable del sistema ANTES de cargar .env
    # Docker pasa INLOCAL via env_file, ejecucion local no la tiene
    inlocal = os.environ.get("INLOCAL")

    if inlocal == "entregable5":
        # INLOCAL existe en las variables de entorno del sistema (Docker o configuracion manual)
        # Cargar el resto de settings directamente desde variables de entorno usando os
        return {
            "db_host": os.environ.get("DB_HOST", "localhost"),
            "db_port": os.environ.get("DB_PORT", "5432"),
            "db_name": os.environ.get("DB_NAME", "entregable5_db"),
            "db_user": os.environ.get("DB_USER", "entregable5_user"),
            "db_password": os.environ.get("DB_PASSWORD", "entregable5_pass"),
            "source": "env_system",
        }

    # INLOCAL no existe en el sistema: leer directamente del archivo .env
    load_dotenv(BASE_DIR / ".env")
    return {
        "db_host": os.getenv("DB_HOST", "localhost"),
        "db_port": os.getenv("DB_PORT", "5432"),
        "db_name": os.getenv("DB_NAME", "entregable5_db"),
        "db_user": os.getenv("DB_USER", "entregable5_user"),
        "db_password": os.getenv("DB_PASSWORD", "entregable5_pass"),
        "source": "env_file",
    }


def build_app_config(test_config: dict | None = None) -> dict:
    if test_config:
        return test_config

    db_settings = load_db_settings()
    uri = _database_uri_from_values(
        db_host=db_settings["db_host"],
        db_port=db_settings["db_port"],
        db_name=db_settings["db_name"],
        db_user=db_settings["db_user"],
        db_password=db_settings["db_password"],
    )

    return {
        "SQLALCHEMY_DATABASE_URI": uri,
        "SQLALCHEMY_TRACK_MODIFICATIONS": False,
        "SWAGGER": {
            "title": "Entregable 5 API",
            "uiversion": 3,
        },
    }
