# gui/organization_dialog.py
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QMessageBox, QFormLayout
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont

from models.organization import Organization
from services.contract_service import ContractService


class OrganizationDialog(QDialog):
    def __init__(self, service: ContractService, organization: Organization = None, parent=None):
        super().__init__(parent)
        self.service = service
        self.organization = organization
        self.is_edit = organization is not None

        self.setWindowTitle("Новая организация" if not self.is_edit else "Редактирование организации")
        self.setFixedSize(520, 400)
        self.setStyleSheet("background-color: #1f2937; color: #e5e7eb;")

        self.setup_ui()

        if self.is_edit:
            self.load_data()

    def setup_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(20)
        layout.setContentsMargins(40, 35, 40, 40)
        self.setLayout(layout)

        title = QLabel(self.windowTitle())
        title.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        form = QFormLayout()
        form.setSpacing(16)
        form.setLabelAlignment(Qt.AlignmentFlag.AlignRight)

        self.name_input = QLineEdit()
        self.name_input.setMinimumHeight(42)

        self.address_input = QLineEdit()
        self.address_input.setMinimumHeight(42)

        self.phone_input = QLineEdit()
        self.phone_input.setMinimumHeight(42)

        self.email_input = QLineEdit()
        self.email_input.setMinimumHeight(42)

        form.addRow("Название *:", self.name_input)
        form.addRow("Адрес:", self.address_input)
        form.addRow("Телефон:", self.phone_input)
        form.addRow("Email:", self.email_input)

        layout.addLayout(form)

        btn_layout = QHBoxLayout()
        self.save_button = QPushButton("Сохранить" if not self.is_edit else "Сохранить изменения")
        self.save_button.setMinimumHeight(50)
        self.save_button.clicked.connect(self.save_organization)

        self.cancel_button = QPushButton("Отмена")
        self.cancel_button.setMinimumHeight(50)
        self.cancel_button.clicked.connect(self.reject)

        btn_layout.addStretch()
        btn_layout.addWidget(self.cancel_button)
        btn_layout.addWidget(self.save_button)

        layout.addLayout(btn_layout)

    def load_data(self):
        if self.organization:
            self.name_input.setText(self.organization.name or "")
            self.address_input.setText(self.organization.address or "")
            self.phone_input.setText(self.organization.phone or "")
            self.email_input.setText(self.organization.email or "")

    def save_organization(self):
        name = self.name_input.text().strip()
        if not name:
            QMessageBox.warning(self, "Ошибка", "Название организации обязательно!")
            return

        try:
            # Создаем организацию с правильными параметрами
            if self.is_edit:
                org = Organization(
                    id=self.organization.id,
                    name=name,
                    address=self.address_input.text().strip(),
                    phone=self.phone_input.text().strip(),
                    email=self.email_input.text().strip()
                )
                self.service.update_organization(org)
                QMessageBox.information(self, "Успех", "Организация успешно обновлена!")
            else:
                org = Organization(
                    name=name,
                    address=self.address_input.text().strip(),
                    phone=self.phone_input.text().strip(),
                    email=self.email_input.text().strip()
                )
                self.service.add_organization(org)
                QMessageBox.information(self, "Успех", f"Организация «{name}» успешно добавлена!")

            self.accept()

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось сохранить:\n{str(e)}")