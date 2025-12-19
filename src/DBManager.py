import psycopg2

from config import load_config, setup_logger


class DBManager:
    """Класс для работы с Базой Данных"""

    logger = setup_logger(__name__)

    def __init__(self):
        self.config = load_config()

    def _connect(self, dbname=None):
        """Подключение к БД"""
        config = self.config.copy()
        if dbname:
            config["dbname"] = dbname
        try:
            self.logger.info(f'Успешное подключение к БД {config["dbname"]}')
            return psycopg2.connect(**config)

        except psycopg2.Error as e:
            self.logger.error(e)

    def base_create(self):
        """Создание базы данных"""

        self.logger.debug("Запуск функции: Создание базы данных")

        conn = self._connect("postgres")
        create = f"CREATE DATABASE {self.config['dbname']};"
        check = (
            f"SELECT 1 FROM pg_database " f"WHERE datname = '{self.config['dbname']}';"
        )
        try:
            conn.autocommit = True

            with conn.cursor() as cur:
                cur.execute(check)
                exists = cur.fetchone()

                if not exists:
                    cur.execute(create)
                    self.logger.info(f"Успешное создание {self.config['dbname']}")
                else:
                    self.logger.info(f'База {self.config["dbname"]} уже существует')

        except psycopg2.Error as e:
            self.logger.error(e)
            return e

    def create_table_company(self, table):
        """Для создания или проверки таблицы компаний"""
        self.logger.debug("Запуск функции: Создания избранных компаний")
        self.base_create()
        conn = self._connect()
        create_company = (
            f"CREATE TABLE IF NOT EXISTS {table} ("
            "id INT PRIMARY KEY, "
            "name VARCHAR(50) NOT NULL "
            ")"
        )
        try:
            with conn.cursor() as cur:
                cur.execute(create_company)
                conn.commit()
                self.logger.info("Успешное создание таблицы")

        except psycopg2.Error as e:
            self.logger.error(f"Ошибка создание таблицы {e}")

    def add_selected_company(self, data, table_name="employers"):
        """Добавление избранных компаний в таблицу"""
        self.logger.debug("Запуск функции: Добавление избранных компаний в таблицу")
        self.create_table_company(table_name)

        sql_add_company = (
            f"INSERT INTO {table_name} VALUES (%s, %s)" "ON CONFLICT (id) DO NOTHING"
        )
        conn = self._connect()
        try:
            with conn.cursor() as cur:
                cur.execute(sql_add_company, data)
                conn.commit()
                self.logger.info(f"Успешное добавление ID - {data[0]}")
        except psycopg2.Error as e:
            self.logger.error(e)

    def create_table_vacancy(self):
        """Создает таблицу вакансий конкретной компании"""
        self.logger.debug("Запуск функции: Создание таблицы с вакансиями")
        sql_create_vacancy_table = (
            "CREATE TABLE IF NOT EXISTS vacancies ("
            "id INT PRIMARY KEY, "
            "title VARCHAR(100) NOT NULL, "
            "salary INT DEFAULT 0 NOT NULL, "
            "description TEXT,"
            "employer_id INT REFERENCES employers(id))"
        )
        conn = self._connect()
        try:
            with conn.cursor() as cur:
                cur.execute(sql_create_vacancy_table)
                conn.commit()
                self.logger.info('Таблица "vacancies" успешно создана')
        except psycopg2.Error as e:
            self.logger.error(e)

    def add_vacancy(self, data):
        """Добавление вакансий в таблицу"""
        self.logger.debug("Запуск функции: Добавление вакансии")
        sql_add_vacancy = (
            "INSERT INTO vacancies VALUES (%s, %s, %s, %s, %s)"
            "ON CONFLICT (id) DO NOTHING"
        )
        self.create_table_vacancy()
        conn = self._connect()
        try:
            with conn.cursor() as cur:
                cur.execute(sql_add_vacancy, data)
                conn.commit()
                self.logger.info(f"Вакансия добавлена ID - {data[0]}")
        except psycopg2.Error as e:
            self.logger.error(e)

    def get_companies_and_vacancies_count(self):
        """Список компаний и количество вакансий"""
        sql = (
            "SELECT e.name, COUNT(v.id) as vacancies_count "
            "FROM employers e "
            "LEFT JOIN vacancies v "
            "ON e.id = v.employer_id "
            "GROUP BY e.id, e.name "
            "ORDER BY vacancies_count DESC"
        )
        conn = self._connect()
        try:
            with conn.cursor() as cur:
                cur.execute(sql)
                companies = cur.fetchall()
                return companies
        except psycopg2.Error as e:
            self.logger.error(e)

    def get_all_vacancies(self):
        """Все вакансии с названием компании"""
        sql = (
            "SELECT e.name, v.title, v.salary, "
            "CONCAT('https://hh.ru/vacancy/', v.id) as url "
            "FROM vacancies v "
            "JOIN employers e ON "
            "v.employer_id = e.id "
            "ORDER BY v.salary DESC"
        )
        conn = self._connect()
        try:
            with conn.cursor() as cur:
                cur.execute(sql)
                vacancies = cur.fetchall()
                return vacancies
        except psycopg2.Error as e:
            self.logger.error(e)

    def get_avg_salary(self):
        """Получает среднюю зарплату по вакансиям"""
        sql = "SELECT ROUND(AVG(salary)) FROM vacancies WHERE salary > 0"
        conn = self._connect()
        try:
            with conn.cursor() as cur:
                cur.execute(sql)
                salary = cur.fetchone()
                return salary[0] if salary else 0
        except psycopg2.Error as e:
            self.logger.error(e)

    def get_vacancies_with_higher_salary(self):
        """Вакансии с зарплатой выше средней"""
        sql = (
            "SELECT e.name, v.title, v.salary "
            "FROM vacancies v "
            "JOIN employers e "
            "ON v.employer_id = e.id "
            "WHERE v.salary > (SELECT AVG(salary) "
            "FROM vacancies WHERE salary > 0) "
            "ORDER BY v.salary DESC"
        )
        conn = self._connect()
        try:
            with conn.cursor() as cur:
                cur.execute(sql)
                vacancies = cur.fetchall()
                return vacancies
        except psycopg2.Error as e:
            self.logger.error(e)

    def get_vacancies_with_keyword(self, keyword):
        """Вакансии, в названии которых есть ключевое слово"""
        sql = (
            "SELECT e.name, v.title, v.salary "
            "FROM vacancies v "
            "JOIN employers e "
            "ON v.employer_id = e.id "
            "WHERE LOWER(v.title) LIKE %s "
            "ORDER BY v.salary DESC"
        )
        conn = self._connect()
        try:
            with conn.cursor() as cur:
                cur.execute(sql, (f"%{keyword}%",))
                vacancies = cur.fetchall()
                return vacancies
        except psycopg2.Error as e:
            self.logger.error(e)
