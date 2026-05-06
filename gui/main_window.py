from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QTableWidget, QTableWidgetItem, QHeaderView,
    QMessageBox, QLineEdit, QComboBox, QDialog
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QColor, QBrush

from services.contract_service import ContractService
from models.contract import Contract
from gui.contract_dialog import ContractDialog
from gui.organization_window import OrganizationWindow
from gui.help_window import HelpWindow

class MainWindow(QMainWindow):
    def __init__(self, current_user):
        super().__init__()
        self.current_user = current_user
        self.service = ContractService()

        self.setWindowTitle("Система управления договорами")
        self.setMinimumSize(1100, 650)

        self.setup_ui()
        self.load_contracts()

    def setup_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout()
        central_widget.setLayout(main_layout)
        main_layout.setContentsMargins(15, 15, 15, 15)
        main_layout.setSpacing(15)

        # Заголовок
        header = QLabel(f"Система управления договорами — {self.current_user.login}")
        header.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(header)


        # Панель инструментов
        toolbar = QHBoxLayout()

        self.btn_add = QPushButton("➕ Добавить договор")
        self.btn_edit = QPushButton("✏️ Редактировать договор")
        self.btn_delete = QPushButton("🗑 Удалить договор")
        self.btn_organizations = QPushButton("🏢 Организации")
        self.btn_refresh = QPushButton("🔄 Обновить")
        self.btn_help = QPushButton("❓ Справка")
        self.btn_help.clicked.connect(self.show_help)

        toolbar.addWidget(self.btn_organizations)
        toolbar.addWidget(self.btn_help)  # ← добавь эту строку
        toolbar.addStretch()

        self.btn_add.clicked.connect(self.add_contract)
        self.btn_edit.clicked.connect(self.edit_contract)
        self.btn_delete.clicked.connect(self.delete_contract)
        self.btn_organizations.clicked.connect(self.open_organizations_window)
        self.btn_refresh.clicked.connect(lambda: self.load_contracts())

        toolbar.addWidget(self.btn_add)
        toolbar.addWidget(self.btn_edit)
        toolbar.addWidget(self.btn_delete)
        toolbar.addWidget(self.btn_organizations)
        toolbar.addStretch()
        toolbar.addWidget(self.btn_refresh)

        main_layout.addLayout(toolbar)

        # Фильтры и поиск
        filter_layout = QHBoxLayout()

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Поиск по номеру договора или организации...")
        self.search_input.textChanged.connect(self.filter_table)

        self.status_filter = QComboBox()
        self.status_filter.addItems(["Все статусы", "Активный", "Скоро истечёт", "Истёк"])
        self.status_filter.currentTextChanged.connect(self.filter_table)

        filter_layout.addWidget(QLabel("Поиск:"))
        filter_layout.addWidget(self.search_input)
        filter_layout.addSpacing(20)
        filter_layout.addWidget(QLabel("Статус:"))
        filter_layout.addWidget(self.status_filter)

        main_layout.addLayout(filter_layout)

        # Таблица договоров
        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels([
            "ID", "Номер договора", "Организация", "Начало",
            "Окончание", "Сумма (₽)", "Статус"
        ])

        header = self.table.horizontalHeader()
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)  # Организация
        header.setSectionResizeMode(5, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(6, QHeaderView.ResizeMode.ResizeToContents)

        self.table.setAlternatingRowColors(True)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)

        main_layout.addWidget(self.table)

        # Статусная строка
        self.status_bar = QLabel("Готово")
        self.status_bar.setStyleSheet("color: gray;")
        main_layout.addWidget(self.status_bar)

    def load_contracts(self, contracts=None):
        """Загрузка договоров в таблицу с красивым форматом дат"""
        if contracts is None:
            contracts = self.service.get_all_contracts()

        self.table.setRowCount(len(contracts))

        for row, contract in enumerate(contracts):
            org_name = contract.organization.name if contract.organization else "—"

            # Форматируем даты из YYYY-MM-DD → dd.MM.yyyy
            start_display = contract.start_date
            end_display = contract.end_date

            if start_display and len(start_display) == 10:
                try:
                    y, m, d = start_display.split('-')
                    start_display = f"{d}.{m}.{y}"
                except:
                    pass

            if end_display and len(end_display) == 10:
                try:
                    y, m, d = end_display.split('-')
                    end_display = f"{d}.{m}.{y}"
                except:
                    pass

            # Раскраска статуса
            status_item = QTableWidgetItem(contract.status)
            if contract.status == "Истёк":
                status_item.setForeground(QBrush(QColor("red")))
            elif contract.status == "Скоро истечёт":
                status_item.setForeground(QBrush(QColor("orange")))

            self.table.setItem(row, 0, QTableWidgetItem(str(contract.id)))
            self.table.setItem(row, 1, QTableWidgetItem(contract.number))
            self.table.setItem(row, 2, QTableWidgetItem(org_name))
            self.table.setItem(row, 3, QTableWidgetItem(start_display))
            self.table.setItem(row, 4, QTableWidgetItem(end_display))
            self.table.setItem(row, 5, QTableWidgetItem(f"{contract.amount:,.0f} ₽"))
            self.table.setItem(row, 6, status_item)

        self.status_bar.setText(f"Загружено договоров: {len(contracts)}")

    def filter_table(self):
        """Простая фильтрация по поиску и статусу"""
        search_text = self.search_input.text().lower().strip()
        status_filter = self.status_filter.currentText()

        all_contracts = self.service.get_all_contracts()
        filtered = []

        for contract in all_contracts:
            org_name = contract.organization.name if contract.organization else ""
            text_match = search_text in contract.number.lower() or search_text in org_name.lower()

            status_match = (status_filter == "Все статусы" or
                            contract.status == status_filter)

            if text_match and status_match:
                filtered.append(contract)

        self.load_contracts(filtered)

    def add_contract(self):
        self.current_dialog = ContractDialog(self.service, parent=self)
        if self.current_dialog.exec() == QDialog.DialogCode.Accepted:
            self.load_contracts()
            self.status_bar.setText("Договор успешно добавлен")

    def edit_contract(self):
        current_row = self.table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "Внимание", "Выберите договор для редактирования")
            return

        contract_id = int(self.table.item(current_row, 0).text())
        all_contracts = self.service.get_all_contracts()
        contract_to_edit = next((c for c in all_contracts if c.id == contract_id), None)

        if contract_to_edit:
            self.current_dialog = ContractDialog(self.service, contract=contract_to_edit, parent=self)
            if self.current_dialog.exec() == QDialog.DialogCode.Accepted:
                self.load_contracts()
                self.status_bar.setText("Договор успешно обновлён")

    def delete_contract(self):
        """Удаление договора с русскими кнопками"""
        current_row = self.table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "Внимание", "Выберите договор для удаления")
            return

        contract_id = int(self.table.item(current_row, 0).text())
        contract_number = self.table.item(current_row, 1).text()
        org_name = self.table.item(current_row, 2).text()

        reply = QMessageBox.question(
            self,
            "Подтверждение удаления",
            f"Вы действительно хотите удалить договор №{contract_number}\n"
            f"с организацией «{org_name}»?\n\n"
            "Это действие нельзя отменить.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        # Переводим кнопки на русский
        button_yes = reply == QMessageBox.StandardButton.Yes

        if button_yes:
            try:
                self.service.delete_contract(contract_id)
                self.load_contracts()
                self.status_bar.setText(f"Договор №{contract_number} удалён")
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", f"Не удалось удалить договор:\n{str(e)}")

    def refresh_table(self):
        """Обновление таблицы"""
        self.load_contracts()
        self.status_bar.setText("Таблица обновлена")

    def open_organizations_window(self):
        """Открывает окно управления организациями"""
        self.org_window = OrganizationWindow(self.service)
        self.org_window.show()

    def show_help(self):
        """Открывает окно справки"""
        self.help_window = HelpWindow(self)
        self.help_window.exec()

    def closeEvent(self, event):
        self.service.close()
        event.accept()