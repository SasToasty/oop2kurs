# main.py
import sys
from PyQt6.QtWidgets import QApplication

from gui.login_window import LoginWindow
from gui.main_window import MainWindow


def main():
    app = QApplication(sys.argv)

    # Глобальные переменные для окон (чтобы они не уничтожались)
    login_window = None
    main_window = None

    def on_login_success(user):
        nonlocal main_window
        login_window.close()                    # Закрываем окно логина

        # Создаём главное окно и сохраняем ссылку
        main_window = MainWindow(user)
        main_window.show()

    # Создаём окно авторизации
    login_window = LoginWindow()
    login_window.login_success.connect(on_login_success)
    login_window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()