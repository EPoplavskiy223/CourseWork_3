import bs4


class Vacancy:
    """Класс инициализирует вакансии"""

    def __init__(self, data):
        self.id = self._validate_id(data.get("id"))
        self.title = self._validate_title(data.get("name"))
        self.url = data.get("alternate_url")

        snippet = data.get("snippet") or {}
        self.description = self._validate_description(snippet.get("requirement"))
        self.company_data = self._validate_company_data(data.get("employer"))

        self.salary_data = self._salary_validate(data.get("salary"))

    @staticmethod
    def _validate_id(data):
        """Проверка ID"""
        try:
            if data is None:
                return 0
            else:
                return int(data)
        except ValueError:
            return 0

    @staticmethod
    def _validate_title(data):
        """Проверка должности"""
        if data is None:
            return "Не указано"
        else:
            return data

    @staticmethod
    def _validate_url(data):
        """Проверка ссылки"""
        if data is None:
            return "Не указано"
        else:
            return data

    @staticmethod
    def _validate_description(data):
        """Проверка описания и форматирование"""
        if data is None:
            return "Не указано"
        else:
            soup = bs4.BeautifulSoup(data, "html.parser")
            return soup.get_text()

    @staticmethod
    def _validate_company_data(data):
        """Проверка компаний от вакансий"""
        if data is None or data.get("id") is None:
            return 0
        else:
            return int(data["id"])

    @staticmethod
    def _salary_validate(data: dict | None) -> int:
        """Проверка валидности заплаты"""
        if data is None:
            return 0
        salary_from = data.get("from")
        salary_to = data.get("to")

        if salary_from is not None and salary_to is not None:
            return round((salary_from + salary_to) / 2)
        elif salary_from is not None:
            return int(salary_from)
        elif salary_to is not None:
            return int(salary_to)
        else:
            return 0

    def __str__(self):
        return (
            f"ID: {self.id}\n"
            f"Должность: {self.title}\n"
            f"URL: {self.url}\n"
            f"Требования: {self.description}\n"
            f"Зарплата: {self.salary_data}\n"
            f"ID компании: {self.company_data}\n"
        )

    def vacancy_return(self):
        return (
            self.id,
            self.title,
            self.salary_data,
            self.description,
            self.company_data,
        )
