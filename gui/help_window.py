# gui/help_window.py
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QLabel, QPushButton, QHBoxLayout,
    QTextBrowser
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont


class HelpWindow(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Справка — Система управления договорами")
        self.setFixedSize(700, 520)
        self.setStyleSheet("background-color: #1f2937; color: #e5e7eb;")

        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(25, 25, 25, 25)
        self.setLayout(layout)

        # Заголовок
        title = QLabel("Система управления договорами")
        title.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        version = QLabel("Версия 1.0")
        version.setFont(QFont("Segoe UI", 10))
        version.setAlignment(Qt.AlignmentFlag.AlignCenter)
        version.setStyleSheet("color: #9ca3af;")
        layout.addWidget(version)

        layout.addSpacing(10)

        # Основной текст справки
        help_text = QTextBrowser()
        help_text.setOpenExternalLinks(True)
        help_text.setHtml("""
        <h3>О программе</h3>
        <p>Информационная система предназначена для учёта договоров, заключаемых со сторонними организациями (контрагентами).</p>

        <h4>Основные возможности:</h4>
        <ul>
            <li>Учёт и хранение договоров</li>
            <li>Управление информацией о контрагентах</li>
            <li>Автоматическое определение статуса договора (Активный / Скоро истечёт / Истёк)</li>
            <li>Поиск и фильтрация договоров</li>
            <li>Контроль сроков действия договоров</li>
        </ul>

        <h4>Технологии:</h4>
        <p><b>Язык:</b> Python 3.12<br>
           <b>GUI:</b> PyQt6<br>
           <b>База данных:</b> SQLite<br>
           <b>Среда разработки:</b> PyCharm 2025.2.5</p>

        <p>Программа разработана в рамках курсовой работы по дисциплине 
        «Методы объектно-ориентированного проектирования».</p>
        """)
        layout.addWidget(help_text)

        # Кнопка закрытия
        btn_layout = QHBoxLayout()
        close_btn = QPushButton("Закрыть")
        close_btn.setMinimumHeight(45)
        close_btn.clicked.connect(self.close)
        btn_layout.addStretch()
        btn_layout.addWidget(close_btn)
        layout.addLayout(btn_layout)