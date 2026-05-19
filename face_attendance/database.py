from __future__ import annotations

from typing import Iterable

import mysql.connector
from mysql.connector import Error

from face_attendance.config import APP_ROOT, DB_CONFIG

SCHEMA_PATH = APP_ROOT / "schema.sql"


def get_connection():
    return _connect(database=DB_CONFIG["database"])


def ensure_database_schema() -> None:
    schema_sql = SCHEMA_PATH.read_text(encoding="utf-8")
    bootstrap_conn = _connect(database=None)
    bootstrap_cursor = bootstrap_conn.cursor()
    try:
        bootstrap_cursor.execute(
            f"CREATE DATABASE IF NOT EXISTS {DB_CONFIG['database']} CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
        )
        bootstrap_conn.commit()
    finally:
        bootstrap_cursor.close()
        bootstrap_conn.close()

    conn = get_connection()
    cursor = conn.cursor()
    try:
        for statement in _split_sql_statements(schema_sql):
            cursor.execute(statement)

        _ensure_column(
            cursor,
            table_name="attendance",
            column_name="emotion_label",
            definition="VARCHAR(32) NULL",
        )
        _ensure_column(
            cursor,
            table_name="attendance",
            column_name="emotion_score",
            definition="DECIMAL(6,4) NULL",
        )

        conn.commit()
    finally:
        cursor.close()
        conn.close()


def person_exists(name: str) -> bool:
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT COUNT(*) FROM employees WHERE name = %s", (name,))
        return cursor.fetchone()[0] > 0
    finally:
        cursor.close()
        conn.close()


def _split_sql_statements(schema_sql: str) -> Iterable[str]:
    for chunk in schema_sql.split(";"):
        statement = chunk.strip()
        if statement:
            yield statement


def _ensure_column(cursor, table_name: str, column_name: str, definition: str) -> None:
    cursor.execute(
        """
        SELECT COUNT(*)
        FROM information_schema.COLUMNS
        WHERE TABLE_SCHEMA = %s AND TABLE_NAME = %s AND COLUMN_NAME = %s
        """,
        (DB_CONFIG["database"], table_name, column_name),
    )
    exists = cursor.fetchone()[0] > 0
    if not exists:
        cursor.execute(f"ALTER TABLE {table_name} ADD COLUMN {column_name} {definition}")


def _connect(database: str | None):
    connect_kwargs = {
        "host": DB_CONFIG["host"],
        "user": DB_CONFIG["user"],
        "password": DB_CONFIG["password"],
        "use_pure": True,
        "charset": "utf8mb4",
        "collation": "utf8mb4_unicode_ci",
        "autocommit": False,
    }
    if database:
        connect_kwargs["database"] = database

    try:
        return mysql.connector.connect(**connect_kwargs)
    except Error as exc:
        target_db = database or "(server)"
        raise RuntimeError(
            f"MySQL baglantisi kurulamadı. host={DB_CONFIG['host']} user={DB_CONFIG['user']} database={target_db}. "
            f"Orijinal hata: {exc}"
        ) from exc
