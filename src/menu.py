from src.APIManager import HeadHunter
from src.CompanyManager import Company
from src.DBManager import DBManager
from src.VacancyManager import Vacancy


def fill_database():
    """Заполняет БД 10 компаниями и их вакансиями"""
    api = HeadHunter()
    db = DBManager()

    # 10 популярных IT компаний с hh.ru
    company_ids = [
        1740,  # VK
        15478,  # Яндекс
        3529,  # Сбер
        78638,  # Тинькофф
        2748,  # Ростелеком
        4181,  # ВТБ
        80,  # Альфа-Банк
        1057,  # Касперский
        3776,  # МТС
        3125,  # Магнит
    ]

    print("Начинаем заполнение базы данных...")

    for i, company_id in enumerate(company_ids, 1):
        print(f"[{i}/10] Обрабатываем компанию ID: {company_id}")

        try:
            company_data = api.company_connect("id", str(company_id))
            if company_data:
                company_obj = Company(company_data)
                db.add_selected_company(company_obj.company_return())
                print(f"   Компания добавлена: {company_obj.name}")

                vacancies_data = api.vacancies_connect(company_id)
                vacancy_count = 0
                for vacancy_data in vacancies_data:
                    vacancy_obj = Vacancy(vacancy_data)
                    db.add_vacancy(vacancy_obj.vacancy_return())
                    vacancy_count += 1

                print(f"Вакансий добавлено: {vacancy_count}")
            else:
                print("Не удалось получить данные компании")

        except Exception as e:
            print(f" Ошибка при обработке компании {company_id}: {e}")

    print("\n✅ База данных заполнена!")


def user_menu():
    """Меню для работы с БД"""
    db = DBManager()

    while True:
        print("\n" + "=" * 50)
        print("РАБОТА С БАЗОЙ ДАННЫХ HH.RU")
        print("=" * 50)
        print("1. Список компаний и количество вакансий")
        print("2. Все вакансии")
        print("3. Средняя зарплата")
        print("4. Вакансии с зарплатой выше средней")
        print("5. Поиск вакансий по ключевому слову")
        print("0. Выход")

        choice = input("\nВыберите пункт: ").strip()

        if choice == "1":
            print("\n--- Компании и количество вакансий ---")
            result = db.get_companies_and_vacancies_count()
            for name, count in result:
                print(f"• {name}: {count} вакансий")

        elif choice == "2":
            print("\n--- Все вакансии ---")
            result = db.get_all_vacancies()
            for name, title, salary, url in result[:15]:  # первые 15
                print(f"• {name}")
                print(f"  Должность: {title}")
                print(f"  Зарплата: {salary} руб.")
                print(f"  Ссылка: {url}\n")

        elif choice == "3":
            print("\n--- Средняя зарплата ---")
            avg_salary = db.get_avg_salary()
            print(f"Средняя зарплата по всем вакансиям: {avg_salary} руб.")

        elif choice == "4":
            print("\n--- Вакансии с зарплатой выше средней ---")
            result = db.get_vacancies_with_higher_salary()
            for name, title, salary in result[:15]:
                print(f"• {name} - {title}: {salary} руб.")

        elif choice == "5":
            keyword = input("Введите ключевое слово для поиска: ").strip()
            if keyword:
                print(f"\n--- Результаты поиска по '{keyword}' ---")
                result = db.get_vacancies_with_keyword(keyword)
                if result:
                    for name, title, salary in result:
                        print(f"• {name} - {title}: {salary} руб.")
                else:
                    print("Вакансий не найдено")
            else:
                print("Не введено ключевое слово")

        elif choice == "0":
            print("Выход из программы...")
            break

        else:
            print("Неверный выбор. Попробуйте снова.")

        input("\nНажмите Enter для продолжения...")
