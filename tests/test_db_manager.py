from typing import Generator

import pytest

from src.db_manager import DBManager


@pytest.fixture
def db() -> Generator[DBManager, None, None]:
    """Фикстура: создаёт объект DBManager и очищает таблицы перед каждым тестом."""
    manager = DBManager()
    with manager.conn.cursor() as cur:
        cur.execute("TRUNCATE TABLE vacancies, employers RESTART IDENTITY CASCADE")
        manager.conn.commit()
    yield manager
    manager.close()


def test_get_companies_and_vacancies_count(db: DBManager) -> None:
    """Проверяет, что метод возвращает список кортежей (компания, количество)."""
    with db.conn.cursor() as cur:
        cur.execute("""
            INSERT INTO employers (employer_id, name) VALUES (1, 'Company A'), (2, 'Company B')
        """)
        cur.execute("""
            INSERT INTO vacancies (vacancy_id, employer_id, name) VALUES
            (101, 1, 'Vacancy A1'),
            (102, 1, 'Vacancy A2'),
            (103, 2, 'Vacancy B1')
        """)
        db.conn.commit()

    result = db.get_companies_and_vacancies_count()
    assert len(result) == 2
    assert ("Company A", 2) in result
    assert ("Company B", 1) in result


def test_get_all_vacancies(db: DBManager) -> None:
    """Проверяет, что метод возвращает список всех вакансий с названием компании."""
    with db.conn.cursor() as cur:
        cur.execute("INSERT INTO employers (employer_id, name) VALUES (1, 'Company A')")
        cur.execute("""
            INSERT INTO vacancies (vacancy_id, employer_id, name, salary_from, salary_to, currency, url)
            VALUES (101, 1, 'Vacancy A', 100000, 150000, 'RUR', 'http://example.com')
        """)
        db.conn.commit()

    result = db.get_all_vacancies()
    assert len(result) == 1
    assert result[0][0] == "Company A"
    assert result[0][1] == "Vacancy A"


def test_get_avg_salary(db: DBManager) -> None:
    """Проверяет, что метод возвращает среднюю зарплату."""
    with db.conn.cursor() as cur:
        cur.execute("INSERT INTO employers (employer_id, name) VALUES (1, 'Company A')")
        cur.execute("""
            INSERT INTO vacancies (vacancy_id, employer_id, name, salary_from)
            VALUES (101, 1, 'Vacancy 1', 100000), (102, 1, 'Vacancy 2', 200000)
        """)
        db.conn.commit()

    avg = db.get_avg_salary()
    assert avg == 150000.0


def test_get_vacancies_with_keyword(db: DBManager) -> None:
    """Проверяет поиск вакансий по ключевому слову в названии."""
    with db.conn.cursor() as cur:
        cur.execute("INSERT INTO employers (employer_id, name) VALUES (1, 'Company A')")
        cur.execute("""
            INSERT INTO vacancies (vacancy_id, employer_id, name)
            VALUES (101, 1, 'Python developer'), (102, 1, 'Java developer')
        """)
        db.conn.commit()

    result = db.get_vacancies_with_keyword("Python")
    assert len(result) == 1
    assert "Python developer" in result[0][1]


def test_insert_employer(db: DBManager) -> None:
    """Проверяет вставку компании."""
    employer_data = {
        "id": 10,
        "name": "New Company",
        "url": "url",
        "alternate_url": "alt",
    }
    db.insert_employer(employer_data)

    with db.conn.cursor() as cur:
        cur.execute("SELECT * FROM employers WHERE employer_id = 10")
        row = cur.fetchone()
        assert row is not None
        assert row[1] == "New Company"


def test_insert_vacancy(db: DBManager) -> None:
    """Проверяет вставку вакансии."""
    db.insert_employer({"id": 20, "name": "Company X"})

    vacancy_data = {
        "id": 2001,
        "name": "Test Vacancy",
        "salary": {"from": 100000, "to": 150000, "currency": "RUR"},
        "url": "http://test.ru",
        "alternate_url": "http://test.ru",
    }
    db.insert_vacancy(vacancy_data, 20)

    with db.conn.cursor() as cur:
        cur.execute("SELECT * FROM vacancies WHERE vacancy_id = 2001")
        row = cur.fetchone()
        assert row is not None
        assert row[2] == "Test Vacancy"


def test_insert_employer_duplicate(db: DBManager) -> None:
    """Проверяет, что повторная вставка компании не вызывает ошибку."""
    db.insert_employer({"id": 30, "name": "Duplicate Co"})
    db.insert_employer({"id": 30, "name": "Duplicate Co"})
    assert True


def test_insert_vacancy_duplicate(db: DBManager) -> None:
    """Проверяет, что повторная вставка вакансии не вызывает ошибку."""
    db.insert_employer({"id": 40, "name": "Company Z"})
    vacancy = {
        "id": 4001,
        "name": "Duplicate Vacancy",
        "salary": {"from": 100000, "to": 150000, "currency": "RUR"},
        "url": "http://test.ru",
        "alternate_url": "http://test.ru",
    }
    db.insert_vacancy(vacancy, 40)
    db.insert_vacancy(vacancy, 40)
    assert True


def test_insert_vacancy_no_salary(db: DBManager) -> None:
    """Проверяет вставку вакансии без зарплаты."""
    db.insert_employer({"id": 50, "name": "No Salary Co"})
    vacancy_data = {
        "id": 5001,
        "name": "Vacancy Without Salary",
        "salary": None,
        "url": "http://test.ru",
        "alternate_url": "http://test.ru",
    }
    db.insert_vacancy(vacancy_data, 50)

    with db.conn.cursor() as cur:
        cur.execute(
            "SELECT salary_from, salary_to, currency FROM vacancies WHERE vacancy_id = 5001"
        )
        row = cur.fetchone()
        assert row[0] is None
        assert row[1] is None
        assert row[2] is None


def test_create_tables_twice(db: DBManager) -> None:
    """Проверяет, что повторный вызов create_tables не вызывает ошибку."""
    db.create_tables()
    db.create_tables()
    assert True


def test_close_connection(db: DBManager) -> None:
    """Проверяет, что метод close() закрывает соединение."""
    conn = db.conn
    db.close()
    assert conn.closed != 0


def test_get_vacancies_with_higher_salary(db: DBManager) -> None:
    """Проверяет, что метод возвращает вакансии с зарплатой выше средней."""
    db.insert_employer({"id": 200, "name": "High Salary Co"})

    vacancy1 = {
        "id": 20001,
        "name": "Low Salary",
        "salary": {"from": 50000, "to": 70000, "currency": "RUR"},
        "url": "http://test.ru",
        "alternate_url": "http://test.ru",
    }
    vacancy2 = {
        "id": 20002,
        "name": "High Salary",
        "salary": {"from": 200000, "to": 250000, "currency": "RUR"},
        "url": "http://test.ru",
        "alternate_url": "http://test.ru",
    }
    db.insert_vacancy(vacancy1, 200)
    db.insert_vacancy(vacancy2, 200)

    result = db.get_vacancies_with_higher_salary()
    assert len(result) == 1
    assert result[0][1] == "High Salary"


def test_get_vacancies_with_higher_salary_no_vacancies(db: DBManager) -> None:
    """Проверяет, что при отсутствии вакансий метод возвращает пустой список."""
    # Не вставляем никаких вакансий
    result = db.get_vacancies_with_higher_salary()
    assert result == []
