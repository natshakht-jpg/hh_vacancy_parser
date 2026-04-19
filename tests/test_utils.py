import psycopg2
import pytest
from dotenv import load_dotenv

from src.utils import get_db_connection


def test_get_db_connection() -> None:
    """Проверяет, что подключение к БД устанавливается."""
    load_dotenv()
    conn = get_db_connection()
    assert conn is not None
    conn.close()


def test_get_db_connection_failure(monkeypatch: pytest.MonkeyPatch) -> None:
    """Проверяет, что при ошибке подключения возвращается None."""
    import src.utils as utils

    def mock_connect(*args: object, **kwargs: object) -> None:
        raise psycopg2.OperationalError("Connection failed")

    monkeypatch.setattr(utils, "psycopg2", psycopg2)
    monkeypatch.setattr(psycopg2, "connect", mock_connect)

    conn = utils.get_db_connection()
    assert conn is None
