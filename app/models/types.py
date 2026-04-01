"""
Cross-database UUID type.

PostgreSQL uses the native UUID column type.
SQLite (used in tests) stores UUIDs as CHAR(36) strings.
SQLAlchemy handles the Python-side uuid.UUID <-> string conversion transparently.
"""

import uuid

from sqlalchemy import String, types
from sqlalchemy.dialects.postgresql import UUID as PG_UUID


class GUID(types.TypeDecorator):
    """Platform-independent GUID type.

    Uses PostgreSQL's UUID type when available, otherwise CHAR(36).
    """

    impl = String(36)
    cache_ok = True

    def load_dialect_impl(self, dialect):
        if dialect.name == "postgresql":
            return dialect.type_descriptor(PG_UUID(as_uuid=True))
        return dialect.type_descriptor(String(36))

    def process_bind_param(self, value, dialect):
        if value is None:
            return None
        if dialect.name == "postgresql":
            return value
        return str(value) if isinstance(value, uuid.UUID) else value

    def process_result_value(self, value, dialect):
        if value is None:
            return None
        if isinstance(value, uuid.UUID):
            return value
        return uuid.UUID(value)
