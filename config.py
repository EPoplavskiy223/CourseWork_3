import logging
import os

from dotenv import load_dotenv


def setup_logger(name):
    """Настройка логгера"""
    log_dir = "log"
    os.makedirs(log_dir, exist_ok=True)

    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)

    formatter = logging.Formatter(
        "[%(asctime)s] - %(name)s - %(levelname)8s - [%(funcName)s] - %(message)s"
    )

    file_handler = logging.FileHandler("log/src.log", encoding="utf-8", mode="w")
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    return logger


def load_config():
    """Данные для БД"""
    load_dotenv()

    config = {
        "dbname": os.getenv("DB_NAME"),
        "user": os.getenv("DB_USER"),
        "password": os.getenv("DB_PASSWORD"),
        "host": os.getenv("DB_HOST"),
        "port": os.getenv("DB_PORT"),
    }

    return config
