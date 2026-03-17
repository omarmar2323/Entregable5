import json
import os
from pathlib import Path

from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent.parent
SETTINGS_DB_PATH = BASE_DIR / "settingsDB.json"


def _database_uri_from_values(db_host: str, db_port: str, db_name: str, db_user: str, db_password: str) -> str:
    return f"postgresql+psycopg2://{db_user}:{db_password}@{db_host}:{db_port}/{db_name}"


def load_db_settings() -> dict:
    load_dotenv(BASE_DIR / ".env")

    inlocal = os.getenv("INLOCAL")
    if inlocal == "entregable5":
        return {
            "db_host": os.getenv("DB_HOST", "localhost"),
            "db_port": os.getenv("DB_PORT", "5432"),
            "db_name": os.getenv("DB_NAME", "entregable5_db"),
            "db_user": os.getenv("DB_USER", "entregable5_user"),
            "db_password": os.getenv("DB_PASSWORD", "entregable5_pass"),
            "source": "env",
        }

    with open(SETTINGS_DB_PATH, "r", encoding="utf-8") as settings_file:
        file_settings = json.load(settings_file)

    return {
        "db_host": str(file_settings.get("DB_HOST", "localhost")),
        "db_port": str(file_settings.get("DB_PORT", 5432)),
        "db_name": str(file_settings.get("DB_NAME", "entregable5_db")),
        "db_user": str(file_settings.get("DB_USER", "entregable5_user")),
        "db_password": str(file_settings.get("DB_PASSWORD", "entregable5_pass")),
        "source": "settings_file",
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
