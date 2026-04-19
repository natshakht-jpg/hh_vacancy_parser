import os
from typing import Optional

import psycopg2
from dotenv import load_dotenv

load_dotenv()


def get_db_connection() -> Optional[psycopg2.extensions.connection]:
    """Устанавливает и возвращает соединение с базой данных PostgreSQL."""
    try:
        conn = psycopg2.connect(
            host=os.getenv('DB_HOST'),
            port=os.getenv('DB_PORT'),
            dbname=os.getenv('DB_NAME'),
            user=os.getenv('DB_USER'),
            password=os.getenv('DB_PASSWORD')
        )
        return conn
    except psycopg2.OperationalError:
        return None
