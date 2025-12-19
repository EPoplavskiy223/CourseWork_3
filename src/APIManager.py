import requests

from config import setup_logger


class HeadHunter:
    """Класс для работы с API, для получения данных о вакансиях и компаниях"""

    logger = setup_logger(__name__)

    def __init__(self):
        self.__hh_api = "https://api.hh.ru/"

    def _connect(self, url, params):
        """Подключение к сервису"""
        self.logger.debug("Запуск функции: Подключение к API")
        response = requests.get(url, params=params)
        try:
            response.raise_for_status()
            self.logger.info("Успешное подключение")
            return response.json()

        except requests.exceptions.HTTPError as err:
            self.logger.error("Ошибка подключение", err)
            raise err

    def company_connect(self, company_status=None, id_company=None):
        """Поиск или обновление компаний"""
        self.logger.debug("Запуск функции: Поиск или обновление компаний")
        company_url = self.__hh_api + "employers/"

        params = {
            "area": 1,
            "only_with_vacancies": True,
            "sort_by": "by_vacancies_open",
            "per_page": 100,
        }

        if company_status == "name":
            self.logger.info("Поиск компании по имени")
            company_name = self.user_input("Введите название компании > ")
            params["text"] = company_name
            result = self._connect(company_url, params)
            return result.get("items", []) if result else []

        elif company_status == "id" and id_company is not None:
            self.logger.info(f"Поиск по ID: {id_company}")
            return self._connect(f"{company_url}{id_company}", params)
        else:
            self.logger.info("Поиск всех компаний")
            result = self._connect(company_url, params)
            return result.get("items", []) if result else []

    def vacancies_connect(self, employer_id):
        """Получение вакансий из компании"""
        self.logger.debug("Запуск функции: Вакансии компании")
        url = f"{self.__hh_api}vacancies"
        params = {
            "employer_id": employer_id,
            "area": 1,
            "per_page": 100,
            "only_with_salary": True,
        }
        self.logger.info(f"Получение вакансий компании {employer_id}")
        result = self._connect(url, params)
        return result.get("items", []) if result else []

    def user_input(self, text=None):
        """Сбор данных от пользователя"""
        self.logger.debug("Запуск функции: Пользовательский ввод")
        data = input(text).lower()
        self.logger.info(f"Пользовательский ввод : '{data}'")
        return data
