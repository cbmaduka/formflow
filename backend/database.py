
import os
import psycopg2


def get_db_connection():
    return psycopg2.connect(
        host=os.environ.get("DB_HOST", "database"),
        port=os.environ.get("DB_PORT", "5432"),
        database=os.environ["POSTGRES_DB"],
        user=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"],
        connect_timeout=5
    )
