# gui/organization_window.py
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QTableWidget, QTableWidgetItem, QHeaderView,
    QMessageBox
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QColor, QBrush
from PyQt6.QtWidgets import QDialog
from services.contract_service import ContractService
from gui.organization_dialog import OrganizationDialog


class OrganizationWindow(QMainWindow):
    def __init__(self, service: ContractService):
        super().__init__()
        self.service = service

        self.setWindowTitle("Организации — Контрагенты")
        self.setMinimumSize(950, 620)
        self.setStyleSheet("background-color: #1f2937; color: #e5e7eb;")

        self.setup_ui()
        self.load_organizations()

    def setup_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout()
        central.setLayout(layout)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(15)

        # Заголовок
        title = QLabel("Список организаций (контрагентов)")
        title.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        # Панель кнопок
        btn_layout = QHBoxLayout()
        self.btn_add = QPushButton("➕ Добавить организацию")
        self.btn_edit = QPushButton("✏️ Редактировать")
        self.btn_delete = QPushButton("🗑 Удалить")
        self.btn_refresh = QPushButton("🔄 Обновить")

        self.btn_add.clicked.connect(self.add_organization)
        self.btn_edit.clicked.connect(self.edit_organization)
        self.btn_delete.clicked.connect(self.delete_organization)
        self.btn_refresh.clicked.connect(self.load_organizations)

        btn_layout.addWidget(self.btn_add)
        btn_layout.addWidget(self.btn_edit)
        btn_layout.addWidget(self.btn_delete)
        btn_layout.addStretch()
        btn_layout.addWidget(self.btn_refresh)

        layout.addLayout(btn_layout)

        # Таблица организаций
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["ID", "Название", "Адрес", "Телефон", "Email"])

        header = self.table.horizontalHeader()
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)  # Название
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)  # Адрес

        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)

        layout.addWidget(self.table)

        self.status_label = QLabel("Готово")
        self.status_label.setStyleSheet("color: #9ca3af;")
        layout.addWidget(self.status_label)

    def load_organizations(self):
        organizations = self.service.get_all_organizations()
        self.table.setRowCount(len(organizations))

        for row, org in enumerate(organizations):
            self.table.setItem(row, 0, QTableWidgetItem(str(org.id)))
            self.table.setItem(row, 1, QTableWidgetItem(org.name))
            self.table.setItem(row, 2, QTableWidgetItem(org.address or ""))
            self.table.setItem(row, 3, QTableWidgetItem(org.phone or ""))
            self.table.setItem(row, 4, QTableWidgetItem(org.email or ""))

        self.status_label.setText(f"Всего организаций: {len(organizations)}")

    # gui/organization_window.py

    def add_organization(self):
        """Добавление новой организации"""
        dialog = OrganizationDialog(self.service, parent=self)  # Убираем self.
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.load_organizations()

    def edit_organization(self):
        """Редактирование организации"""
        current_row = self.table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "Внимание", "Выберите организацию для редактирования")
            return

        org_id = int(self.table.item(current_row, 0).text())
        all_orgs = self.service.get_all_organizations()
        org_to_edit = next((o for o in all_orgs if o.id == org_id), None)

        if org_to_edit:
            dialog = OrganizationDialog(self.service, organization=org_to_edit, parent=self)  # Убираем self.
            if dialog.exec() == QDialog.DialogCode.Accepted:
                self.load_organizations()

    def delete_organization(self):
        current_row = self.table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "Внимание", "Выберите организацию для удаления")
            return

        org_id = int(self.table.item(current_row, 0).text())
        org_name = self.table.item(current_row, 1).text()

        contracts = self.service.get_all_contracts()
        related = [c for c in contracts if c.organization_id == org_id]

        if related:
            reply = QMessageBox.warning(
                self,
                "Предупреждение",
                f"У организации «{org_name}» есть {len(related)} договор(ов).\n\n"
                "Все эти договоры будут удалены вместе с организацией.\n\nПродолжить?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            if reply != QMessageBox.StandardButton.Yes:
                return

        reply = QMessageBox.question(
            self,
            "Подтверждение удаления",
            f"Удалить организацию «{org_name}»?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            try:
                self.service.delete_organization(org_id)
                self.load_organizations()
                self.status_label.setText(f"Организация «{org_name}» удалена")
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", f"Не удалось удалить организацию:\n{str(e)}")

    def closeEvent(self, event):
        event.accept()