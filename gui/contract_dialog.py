# gui/contract_dialog.py
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QDateEdit, QDoubleSpinBox, QComboBox,
    QMessageBox, QFormLayout
)
from PyQt6.QtCore import Qt, QDate
from PyQt6.QtGui import QFont

from models.contract import Contract
from services.contract_service import ContractService
from gui.organization_dialog import OrganizationDialog


class ContractDialog(QDialog):
    def __init__(self, service: ContractService, contract: Contract = None, parent=None):
        super().__init__(parent)
        self.service = service
        self.contract = contract
        self.is_edit = contract is not None

        self.setWindowTitle("Новый договор" if not self.is_edit else "Редактирование договора")
        self.setFixedSize(540, 500)
        self.setStyleSheet("background-color: #1f2937; color: #e5e7eb;")

        self.setup_ui()
        self.load_organizations()

        if self.is_edit:
            self.load_contract_data()

    def setup_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(18)
        layout.setContentsMargins(45, 35, 45, 40)
        self.setLayout(layout)

        form = QFormLayout()
        form.setSpacing(16)
        form.setLabelAlignment(Qt.AlignmentFlag.AlignRight)

        # Номер договора с автогенерацией
        self.number_input = QLineEdit()
        if not self.is_edit:
            self.number_input.setText(self.generate_contract_number())
        self.number_input.setMinimumHeight(42)

        # Организация + кнопка добавления
        org_layout = QHBoxLayout()
        self.org_combo = QComboBox()
        self.org_combo.setMinimumHeight(42)

        self.btn_add_org = QPushButton("+")
        self.btn_add_org.setFixedSize(40, 42)
        self.btn_add_org.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        self.btn_add_org.clicked.connect(self.add_new_organization)

        org_layout.addWidget(self.org_combo, 1)
        org_layout.addWidget(self.btn_add_org)

        # Даты и сумма
        self.start_date = QDateEdit()
        self.start_date.setCalendarPopup(True)
        self.start_date.setDisplayFormat("dd.MM.yyyy")
        self.start_date.setDate(QDate.currentDate())
        self.start_date.setMinimumHeight(42)

        self.end_date = QDateEdit()
        self.end_date.setCalendarPopup(True)
        self.end_date.setDisplayFormat("dd.MM.yyyy")
        self.end_date.setDate(QDate.currentDate().addDays(365))
        self.end_date.setMinimumHeight(42)

        self.amount_input = QDoubleSpinBox()
        self.amount_input.setMinimum(0)
        self.amount_input.setMaximum(100_000_000)
        self.amount_input.setDecimals(2)
        self.amount_input.setPrefix("₽ ")
        self.amount_input.setMinimumHeight(42)

        form.addRow("Номер договора:", self.number_input)
        form.addRow("Организация:", org_layout)
        form.addRow("Дата начала:", self.start_date)
        form.addRow("Дата окончания:", self.end_date)
        form.addRow("Сумма договора:", self.amount_input)

        layout.addLayout(form)

        # Кнопки сохранения
        btn_layout = QHBoxLayout()
        self.save_button = QPushButton("Сохранить договор")
        self.save_button.setMinimumHeight(50)
        self.save_button.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        self.save_button.clicked.connect(self.save_contract)

        self.cancel_button = QPushButton("Отмена")
        self.cancel_button.setMinimumHeight(50)
        self.cancel_button.clicked.connect(self.reject)

        btn_layout.addStretch()
        btn_layout.addWidget(self.cancel_button)
        btn_layout.addWidget(self.save_button)

        layout.addLayout(btn_layout)

    def generate_contract_number(self):
        """Генерирует следующий номер: №001, №002 и т.д."""
        try:
            all_contracts = self.service.get_all_contracts()
            if not all_contracts:
                return "№001"

            max_num = 0
            for c in all_contracts:
                num_str = c.number.replace("№", "").strip()
                if num_str.isdigit():
                    max_num = max(max_num, int(num_str))

            return f"№{max_num + 1:03d}"
        except:
            return "№001"

    def add_new_organization(self):
        """Открывает окно добавления новой организации"""
        dialog = OrganizationDialog(self.service, parent=self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.load_organizations()
            self.org_combo.setCurrentIndex(self.org_combo.count() - 1)

    def load_organizations(self):
        organizations = self.service.get_all_organizations()
        self.org_combo.clear()

        for org in organizations:
            self.org_combo.addItem(org.name, org.id)

        if not organizations:
            self.org_combo.addItem("— Нет организаций —", None)

    def load_contract_data(self):
        if not self.contract:
            return

        self.number_input.setText(self.contract.number)

        index = self.org_combo.findData(self.contract.organization_id)
        if index >= 0:
            self.org_combo.setCurrentIndex(index)

        if self.contract.start_date:
            self.start_date.setDate(QDate.fromString(self.contract.start_date, "yyyy-MM-dd"))
        if self.contract.end_date:
            self.end_date.setDate(QDate.fromString(self.contract.end_date, "yyyy-MM-dd"))

        self.amount_input.setValue(self.contract.amount)

    def save_contract(self):
        number = self.number_input.text().strip()
        org_id = self.org_combo.currentData()
        start_date = self.start_date.date().toString("yyyy-MM-dd")
        end_date = self.end_date.date().toString("yyyy-MM-dd")
        amount = self.amount_input.value()

        if not number:
            QMessageBox.warning(self, "Ошибка", "Введите номер договора!")
            return
        if org_id is None:
            QMessageBox.warning(self, "Ошибка", "Выберите организацию!")
            return
        if amount <= 0:
            QMessageBox.warning(self, "Ошибка", "Сумма должна быть больше нуля!")
            return

        if self.start_date.date() > self.end_date.date():
            QMessageBox.warning(self, "Ошибка дат", "Дата начала не может быть позже даты окончания!")
            return

        try:
            contract = Contract(
                number=number,
                organization_id=org_id,
                start_date=start_date,
                end_date=end_date,
                amount=amount
            )

            if self.is_edit:
                contract.id = self.contract.id
                self.service.update_contract(contract)
                QMessageBox.information(self, "Успех", "Договор успешно обновлён!")
            else:
                self.service.add_contract(contract)
                QMessageBox.information(self, "Успех", "Договор успешно добавлен!")

            self.accept()

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось сохранить:\n{str(e)}")