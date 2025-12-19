from src.menu import fill_database, user_menu

if __name__ == "__main__":
    print("ПРОГРАММА ДЛЯ РАБОТЫ С ВАКАНСИЯМИ HH.RU")
    print("=" * 50)

    fill_database()

    user_menu()
