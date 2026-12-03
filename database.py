import os
from pathlib import Path

import psycopg2
from dotenv import dotenv_values


def database_settings():
    required = ("DB_HOST", "DB_PORT", "DB_NAME", "DB_USER", "DB_PASSWORD")
    file_settings = dotenv_values(Path(__file__).with_name(".env"))
    settings = {key: os.environ.get(key, file_settings.get(key)) for key in required}
    missing = [key for key in required if not settings.get(key)]
    if missing:
        raise SystemExit(f"Missing database settings: {', '.join(missing)}")
    return settings


def connect_database():
    settings = database_settings()
    return psycopg2.connect(
        host=settings["DB_HOST"],
        port=settings["DB_PORT"],
        dbname=settings["DB_NAME"],
        user=settings["DB_USER"],
        password=settings["DB_PASSWORD"],
    )
