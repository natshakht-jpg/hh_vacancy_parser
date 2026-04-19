from typing import List, Optional

from src.utils import get_db_connection


class DBManager:
    """Класс для работы с базой данных."""

    def __init__(self):
        """При создании объекта сразу подключаемся к БД."""
        self.conn = get_db_connection()

    def create_tables(self):
        """Создаёт таблицы employers и vacancies, если они ещё не существуют."""
        with self.conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS employers (
                    employer_id INTEGER PRIMARY KEY,
                    name VARCHAR(255) NOT NULL,
                    url VARCHAR(255),
                    alternate_url VARCHAR(255)
                )
            """)
            cur.execute("""
                CREATE TABLE IF NOT EXISTS vacancies (
                    vacancy_id INTEGER PRIMARY KEY,
                    employer_id INTEGER REFERENCES employers(employer_id),
                    name VARCHAR(255) NOT NULL,
                    salary_from INTEGER,
                    salary_to INTEGER,
                    currency VARCHAR(3),
                    url VARCHAR(255),
                    alternate_url VARCHAR(255)
                )
            """)
            self.conn.commit()

    def insert_employer(self, employer_data: dict):
        """Вставляет данные о компании в таблицу employers."""
        with self.conn.cursor() as cur:
            cur.execute("""
                INSERT INTO employers (employer_id, name, url, alternate_url)
                VALUES (%s, %s, %s, %s)
                ON CONFLICT (employer_id) DO NOTHING
            """, (
                employer_data['id'],
                employer_data['name'],
                employer_data.get('url'),
                employer_data.get('alternate_url')
            ))
            self.conn.commit()

    def insert_vacancy(self, vacancy_data: dict, employer_id: int):
        """Вставляет данные о вакансии в таблицу vacancies."""
        salary = vacancy_data.get('salary')
        salary_from = salary.get('from') if salary else None
        salary_to = salary.get('to') if salary else None
        currency = salary.get('currency') if salary else None

        with self.conn.cursor() as cur:
            cur.execute("""
                INSERT INTO vacancies (
                    vacancy_id, employer_id, name, salary_from, salary_to, currency, url, alternate_url
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (vacancy_id) DO NOTHING
            """, (
                vacancy_data['id'],
                employer_id,
                vacancy_data['name'],
                salary_from,
                salary_to,
                currency,
                vacancy_data.get('url'),
                vacancy_data.get('alternate_url')
            ))
            self.conn.commit()

    def get_companies_and_vacancies_count(self) -> List[tuple]:
        """Возвращает список всех компаний и количество вакансий у каждой."""
        with self.conn.cursor() as cur:
            cur.execute("""
                SELECT e.name, COUNT(v.vacancy_id)
                FROM employers e
                LEFT JOIN vacancies v ON e.employer_id = v.employer_id
                GROUP BY e.employer_id
                ORDER BY e.name
            """)
            return cur.fetchall()

    def get_all_vacancies(self) -> List[tuple]:
        """Возвращает список всех вакансий с названием компании, вакансии, зарплатой и ссылкой."""
        with self.conn.cursor() as cur:
            cur.execute("""
                SELECT e.name, v.name, v.salary_from, v.salary_to, v.currency, v.url
                FROM vacancies v
                JOIN employers e ON v.employer_id = e.employer_id
            """)
            return cur.fetchall()

    def get_avg_salary(self) -> Optional[float]:
        """Возвращает среднюю зарплату по всем вакансиям (используем salary_from)."""
        with self.conn.cursor() as cur:
            cur.execute("""
                SELECT AVG(salary_from) FROM vacancies WHERE salary_from IS NOT NULL
            """)
            return cur.fetchone()[0]

    def get_vacancies_with_higher_salary(self) -> List[tuple]:
        """Возвращает список вакансий с зарплатой выше средней."""
        avg = self.get_avg_salary()
        if avg is None:
            return []
        with self.conn.cursor() as cur:
            cur.execute("""
                SELECT e.name, v.name, v.salary_from, v.salary_to, v.currency, v.url
                FROM vacancies v
                JOIN employers e ON v.employer_id = e.employer_id
                WHERE v.salary_from > %s
            """, (avg,))
            return cur.fetchall()

    def get_vacancies_with_keyword(self, keyword: str) -> List[tuple]:
        """Возвращает список вакансий, в названии которых содержится ключевое слово."""
        with self.conn.cursor() as cur:
            cur.execute("""
                SELECT e.name, v.name, v.salary_from, v.salary_to, v.currency, v.url
                FROM vacancies v
                JOIN employers e ON v.employer_id = e.employer_id
                WHERE v.name ILIKE %s
            """, (f'%{keyword}%',))
            return cur.fetchall()

    def close(self):
        """Закрывает соединение с БД."""
        if self.conn:
            self.conn.close()
