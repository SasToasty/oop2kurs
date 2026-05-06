# models/user.py
from dataclasses import dataclass
from typing import Optional


@dataclass
class User:
    id: Optional[int] = None
    login: str = ""
    password: str = ""
    role: str = "user"

    @classmethod
    def from_row(cls, row) -> "User":
        if row is None:
            return cls()
        return cls(
            id=row["id"],
            login=row["login"],
            password=row["password"],
            role=row["role"],
        )