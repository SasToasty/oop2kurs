# models/organization.py
from dataclasses import dataclass
from typing import Optional


@dataclass
class Organization:
    id: Optional[int] = None
    name: str = ""
    address: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None

    @classmethod
    def from_row(cls, row) -> "Organization":
        """Создание объекта Organization из sqlite3.Row"""
        if row is None:
            return cls()

        return cls(
            id=row["id"],
            name=row["name"],
            address=row["address"] if "address" in row.keys() else None,
            phone=row["phone"] if "phone" in row.keys() else None,
            email=row["email"] if "email" in row.keys() else None,
        )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "address": self.address,
            "phone": self.phone,
            "email": self.email,
        }

    def __str__(self):
        return self.name or f"Организация #{self.id}"