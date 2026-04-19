from src.db_manager import DBManager

def main():
    db = DBManager()

    print("\n1. Компании и количество вакансий:")
    for company, count in db.get_companies_and_vacancies_count():
        print(f"  {company}: {count}")

    print("\n2. Все вакансии:")
    for vac in db.get_all_vacancies():
        print(f"  {vac}")

    print("\n3. Средняя зарплата (по salary_from):")
    avg = db.get_avg_salary()
    print(f"  {avg:.2f} руб." if avg else "  Нет данных")

    print("\n4. Вакансии с зарплатой выше средней:")
    for vac in db.get_vacancies_with_higher_salary():
        print(f"  {vac}")

    print("\n5. Вакансии с ключевым словом 'Python':")
    for vac in db.get_vacancies_with_keyword('Python'):
        print(f"  {vac}")

    db.close()

if __name__ == "__main__":
    main()
