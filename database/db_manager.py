# database/db_manager.py
import sqlite3
import os
from pathlib import Path

class DatabaseManager:
    def __init__(self, db_name="contracts.db"):
        # Путь относительно корня проекта
        self.db_path = Path(__file__).parent.parent / db_name
        self.conn = None
        self.cursor = None

    def connect(self):
        """Подключение к базе данных"""
        try:
            self.conn = sqlite3.connect(self.db_path)
            self.conn.row_factory = sqlite3.Row  # чтобы получать словари вместо кортежей
            self.cursor = self.conn.cursor()
            print(f"Подключено к базе данных: {self.db_path}")
        except sqlite3.Error as e:
            print(f"Ошибка подключения к базе данных: {e}")
            raise

    def disconnect(self):
        """Закрытие соединения"""
        if self.conn:
            self.conn.close()
            print("Соединение с базой данных закрыто")

    def create_tables(self):
        """Создание необходимых таблиц, если их ещё нет"""
        self.connect()

        # Таблица организаций
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS organizations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                address TEXT,
                phone TEXT,
                email TEXT
            )
        """)

        # Таблица пользователей (для авторизации)
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                login TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                role TEXT DEFAULT 'user'
            )
        """)

        # Таблица договоров
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS contracts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                number TEXT UNIQUE NOT NULL,
                organization_id INTEGER NOT NULL,
                start_date TEXT NOT NULL,      -- 'YYYY-MM-DD'
                end_date TEXT NOT NULL,        -- 'YYYY-MM-DD'
                amount REAL NOT NULL,
                status TEXT NOT NULL DEFAULT 'Активный',
                FOREIGN KEY (organization_id) REFERENCES organizations(id) ON DELETE RESTRICT
            )
        """)

        self.conn.commit()
        print("Таблицы проверены / созданы")

    def execute_query(self, query, params=(), fetch_one=False, commit=False):
        """Универсальный метод выполнения запросов"""
        if not self.conn:
            self.connect()

        try:
            self.cursor.execute(query, params)
            if commit:
                self.conn.commit()

            if fetch_one:
                return self.cursor.fetchone()
            elif "SELECT" in query.upper():
                return self.cursor.fetchall()
            return None
        except sqlite3.Error as e:
            print(f"Ошибка выполнения запроса: {e}")
            print(f"Запрос: {query}")
            print(f"Параметры: {params}")
            self.conn.rollback()
            raise

    def __enter__(self):
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.disconnect()