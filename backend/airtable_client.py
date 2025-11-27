"""Cliente Airtable baseado no SDK oficial PyAirtable."""
from __future__ import annotations

import os
from typing import Any, Dict, List

from pyairtable import Table


class AirtableError(RuntimeError):
    """Exceção personalizada para destacar problemas na API do Airtable."""


class AirtableClient:
    def __init__(self, api_key: str, base_id: str, table_name: str) -> None:
        if not api_key or not base_id or not table_name:
            raise AirtableError("Credenciais Airtable incompletas")
        self.table = Table(api_key, base_id, table_name)

    @classmethod
    def from_env(cls) -> "AirtableClient":
        return cls(
            api_key=os.getenv("AIRTABLE_API_KEY", ""),
            base_id=os.getenv("AIRTABLE_BASE_ID", ""),
            table_name=os.getenv("AIRTABLE_TABLE_NAME", ""),
        )

    # ---------------------------- CRUD ---------------------------- #
    def list_products(self) -> List[Dict[str, Any]]:
        return [self._serialize_record(record) for record in self.table.all()]

    def get_product(self, record_id: str) -> Dict[str, Any]:
        record = self.table.get(record_id)
        return self._serialize_record(record)

    def create_product(self, fields: Dict[str, Any]) -> Dict[str, Any]:
        record = self.table.create(fields)
        return self._serialize_record(record)

    def update_product(self, record_id: str, fields: Dict[str, Any], partial: bool = False) -> Dict[str, Any]:
        method = self.table.update if partial else self.table.replace
        record = method(record_id, fields)
        return self._serialize_record(record)

    def delete_product(self, record_id: str) -> None:
        self.table.delete(record_id)

    # --------------------------- Utils ----------------------------- #
    @staticmethod
    def _serialize_record(record: Dict[str, Any]) -> Dict[str, Any]:
        fields = record.get("fields", {})
        return {
            "id": record.get("id"),
            "titulo": fields.get("titulo", ""),
            "descricao": fields.get("descricao", ""),
            "categoria": fields.get("categoria", ""),
            "preco": fields.get("preco", 0.0),
            "unidade_medida": fields.get("unidade_medida", "un"),
            "estoque": fields.get("estoque", 0),
            "produtor": fields.get("produtor", ""),
            "criado_em": fields.get("criado_em"),
            "atualizado_em": fields.get("atualizado_em"),
        }
