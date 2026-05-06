# services/contract_service.py
from datetime import datetime
from typing import List, Optional, Tuple

from database.db_manager import DatabaseManager
from models.contract import Contract
from models.organization import Organization


class ContractService:
    def __init__(self):
        self.db = DatabaseManager()

    def add_organization(self, organization: Organization) -> int:
        """Добавление новой организации. Возвращает id созданной записи"""
        query = """
            INSERT INTO organizations (name, address, phone, email)
            VALUES (?, ?, ?, ?)
        """
        params = (organization.name, organization.address, organization.phone, organization.email)

        self.db.execute_query(query, params, commit=True)

        # Получаем последний вставленный id
        result = self.db.execute_query("SELECT last_insert_rowid() as id", fetch_one=True)
        return result["id"] if result else None

    def update_organization(self, organization: Organization) -> bool:
        """Обновление организации в базе"""
        query = """
                  UPDATE organizations 
                  SET name = ?, address = ?, phone = ?, email = ?
                  WHERE id = ?
              """
        params = (organization.name, organization.address, organization.phone,
                  organization.email, organization.id)
        self.db.execute_query(query, params, commit=True)
        return True

    def delete_organization(self, org_id: int) -> bool:
        """Удаление организации + всех связанных договоров"""
        # Удаляем все договоры этой организации
        self.db.execute_query(
            "DELETE FROM contracts WHERE organization_id = ?",
            (org_id,), commit=True
        )
        # Удаляем саму организацию
        self.db.execute_query(
            "DELETE FROM organizations WHERE id = ?",
            (org_id,), commit=True
        )
        return True

    def get_all_organizations(self) -> List[Organization]:
        """Получить список всех организаций"""
        query = "SELECT * FROM organizations ORDER BY name"
        rows = self.db.execute_query(query)
        return [Organization.from_row(row) for row in rows]

    def add_contract(self, contract: Contract) -> int:
        """Добавление нового договора. Возвращает id созданной записи"""
        # Сначала обновляем статус перед сохранением
        contract.update_status()

        query = """
            INSERT INTO contracts 
            (number, organization_id, start_date, end_date, amount, status)
            VALUES (?, ?, ?, ?, ?, ?)
        """
        params = (
            contract.number,
            contract.organization_id,
            contract.start_date,
            contract.end_date,
            contract.amount,
            contract.status
        )

        self.db.execute_query(query, params, commit=True)

        result = self.db.execute_query("SELECT last_insert_rowid() as id", fetch_one=True)
        return result["id"] if result else None

    def get_all_contracts(self) -> List[Contract]:
        """Получить все договоры с названием организации (через JOIN)"""
        query = """
            SELECT c.*, o.name as org_name, o.address as org_address,
                   o.phone as org_phone, o.email as org_email
            FROM contracts c
            LEFT JOIN organizations o ON c.organization_id = o.id
            ORDER BY c.start_date DESC
        """
        rows = self.db.execute_query(query)
        contracts = []
        for row in rows:
            contract = Contract.from_row(row, with_org=True)
            # Обновляем статус на текущую дату
            contract.update_status()
            contracts.append(contract)
        return contracts

    def get_contracts_by_status(self, status: str) -> List[Contract]:
        """Получить договоры по статусу"""
        contracts = self.get_all_contracts()
        return [c for c in contracts if c.status == status]

    def delete_contract(self, contract_id: int) -> bool:
        """Удаление договора по id"""
        query = "DELETE FROM contracts WHERE id = ?"
        self.db.execute_query(query, (contract_id,), commit=True)
        return True

    def update_contract(self, contract: Contract) -> bool:
        """Обновление существующего договора"""
        contract.update_status()

        query = """
            UPDATE contracts 
            SET number = ?, organization_id = ?, start_date = ?, 
                end_date = ?, amount = ?, status = ?
            WHERE id = ?
        """
        params = (
            contract.number,
            contract.organization_id,
            contract.start_date,
            contract.end_date,
            contract.amount,
            contract.status,
            contract.id
        )
        self.db.execute_query(query, params, commit=True)
        return True

    def close(self):
        """Закрытие соединения с БД"""
        self.db.disconnect()

