# gui/login_window.py
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QLineEdit,
    QPushButton, QMessageBox
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont

from services.contract_service import ContractService
from models.user import User


class LoginWindow(QWidget):
    login_success = pyqtSignal(User)

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Авторизация — Система управления договорами")
        self.setFixedSize(480, 560)  # Еще увеличил высоту для замка

        # Простой тёмный фон для всего окна
        self.setStyleSheet("""
            QWidget {
                background-color: #1f2937;
            }
        """)

        self.service = ContractService()
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(16)
        layout.setContentsMargins(55, 40, 55, 30)  # Увеличил верхний отступ
        self.setLayout(layout)

        # Контейнер для замка с дополнительным пространством
        lock_container = QWidget()
        lock_container.setStyleSheet("background: transparent;")
        lock_layout = QVBoxLayout(lock_container)
        lock_layout.setContentsMargins(0, 0, 0, 0)

        # Иконка замка (большая) - уменьшил размер и добавил отступы
        lock = QLabel("🔐")
        lock.setFont(QFont("Segoe UI", 48))  # Уменьшил с 52 до 48
        lock.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lock.setStyleSheet("padding: 0px; margin: 0px; background: transparent;")
        lock_layout.addWidget(lock)

        layout.addWidget(lock_container)

        # Добавляем немного пространства после замка
        layout.addSpacing(8)

        # Основной заголовок
        title = QLabel("Вход в систему")
        title.setFont(QFont("Segoe UI", 19, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("color: #f1f5f9; padding: 0px; margin: 0px;")
        layout.addWidget(title)

        subtitle = QLabel("Введите данные для входа")
        subtitle.setFont(QFont("Segoe UI", 10))
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setStyleSheet("color: #94a3b8; padding: 0px; margin: 0px;")
        layout.addWidget(subtitle)

        layout.addSpacing(24)

        # Логин
        login_label = QLabel("Логин")
        login_label.setStyleSheet("color: #e2e8f0; padding-bottom: 6px;")
        login_label.setFont(QFont("Segoe UI", 10))
        self.login_input = QLineEdit()
        self.login_input.setText("admin")
        self.login_input.setMinimumHeight(44)
        self.login_input.setStyleSheet("""
            QLineEdit {
                background-color: #2d3a4a;
                border: 1px solid #4a5a6a;
                border-radius: 6px;
                padding: 10px;
                color: #f1f5f9;
                font-size: 13px;
            }
            QLineEdit:focus {
                border: 1px solid #2563eb;
            }
        """)

        layout.addWidget(login_label)
        layout.addWidget(self.login_input)

        # Пароль
        pass_label = QLabel("Пароль")
        pass_label.setStyleSheet("color: #e2e8f0; padding-bottom: 6px; padding-top: 8px;")
        pass_label.setFont(QFont("Segoe UI", 10))
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_input.setText("admin")
        self.password_input.setMinimumHeight(44)
        self.password_input.setStyleSheet("""
            QLineEdit {
                background-color: #2d3a4a;
                border: 1px solid #4a5a6a;
                border-radius: 6px;
                padding: 10px;
                color: #f1f5f9;
                font-size: 13px;
            }
            QLineEdit:focus {
                border: 1px solid #2563eb;
            }
        """)

        layout.addWidget(pass_label)
        layout.addWidget(self.password_input)

        layout.addSpacing(28)

        # Кнопка "Войти"
        self.login_button = QPushButton("Войти")
        self.login_button.setMinimumHeight(48)
        self.login_button.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        self.login_button.setStyleSheet("""
            QPushButton {
                background-color: #2563eb;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 12px;
            }
            QPushButton:hover {
                background-color: #1d4ed8;
            }
            QPushButton:pressed {
                background-color: #1e40af;
            }
        """)
        self.login_button.clicked.connect(self.handle_login)
        layout.addWidget(self.login_button)

        # Сообщение об ошибке
        self.status_label = QLabel("")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status_label.setStyleSheet("color: #fca5a5; padding-top: 8px;")
        self.status_label.setFont(QFont("Segoe UI", 10))
        layout.addWidget(self.status_label)

        # Горячие клавиши
        self.login_input.returnPressed.connect(self.handle_login)
        self.password_input.returnPressed.connect(self.handle_login)

    def handle_login(self):
        login = self.login_input.text().strip()
        password = self.password_input.text().strip()

        if not login or not password:
            self.show_error("Введите логин и пароль")
            return

        try:
            user_row = self.service.db.execute_query(
                "SELECT * FROM users WHERE login = ? AND password = ?",
                (login, password),
                fetch_one=True
            )

            if user_row:
                user = User.from_row(user_row)
                print(f"Тест №1 - 'Подключение к БД' пройден")
                print(f"✅ Успешный вход: {user.login}")
                self.login_success.emit(user)
                self.close()
            else:
                self.show_error("Неверный логин или пароль")
                self.password_input.clear()
                self.password_input.setFocus()

        except Exception as e:
            self.show_error(f"Ошибка: {str(e)}")

    def show_error(self, message: str):
        self.status_label.setText(message)

    def closeEvent(self, event):
        self.service.close()
        event.accept()