# models/contract.py
from dataclasses import dataclass
from datetime import datetime
from typing import Optional

from models.organization import Organization


@dataclass
class Contract:
    id: Optional[int] = None
    number: str = ""
    organization_id: int = 0
    start_date: str = ""          # 'YYYY-MM-DD'
    end_date: str = ""            # 'YYYY-MM-DD'
    amount: float = 0.0
    status: str = "Активный"

    organization: Optional[Organization] = None  # для join-запросов (опционально)

    @classmethod
    def from_row(cls, row, with_org: bool = False) -> "Contract":
        """Создание объекта Contract из sqlite3.Row"""
        if row is None:
            return cls()

        # Базовые поля договора
        obj = cls(
            id=row["id"],
            number=row["number"],
            organization_id=row["organization_id"],
            start_date=row["start_date"],
            end_date=row["end_date"],
            amount=float(row["amount"]),
            status=row["status"],
        )

        # Подтягиваем данные организации через JOIN
        if with_org:
            org_name = None
            if "org_name" in row.keys() and row["org_name"]:
                org_name = row["org_name"]
            elif "name" in row.keys() and row["name"]:
                org_name = row["name"]

            if org_name:
                obj.organization = Organization(
                    id=row["organization_id"],
                    name=org_name,
                    address=row["org_address"] if "org_address" in row.keys() else None,
                    phone=row["org_phone"] if "org_phone" in row.keys() else None,
                    email=row["org_email"] if "org_email" in row.keys() else None,
                )

        return obj

    def to_dict(self, include_org: bool = False) -> dict:
        data = {
            "id": self.id,
            "number": self.number,
            "organization_id": self.organization_id,
            "start_date": self.start_date,
            "end_date": self.end_date,
            "amount": self.amount,
            "status": self.status,
        }
        if include_org and self.organization:
            data["organization"] = self.organization.to_dict()
        return data

    def calculate_status(self, current_date: Optional[str] = None) -> str:
        """Вычисляет актуальный статус на указанную дату (или сегодня)"""
        if not self.end_date:
            return "Активный"

        if current_date is None:
            current_date = datetime.now().strftime("%Y-%m-%d")

        end = datetime.strptime(self.end_date, "%Y-%m-%d")
        today = datetime.strptime(current_date, "%Y-%m-%d")

        if today > end:
            return "Истёк"
        elif (end - today).days <= 30:
            return "Скоро истечёт"
        else:
            return "Активный"

    def update_status(self, current_date: Optional[str] = None):
        """Обновляет поле status в объекте"""
        self.status = self.calculate_status(current_date)