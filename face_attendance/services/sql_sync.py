from __future__ import annotations

import openpyxl

from face_attendance.config import get_active_excel_path
from face_attendance.database import ensure_database_schema, get_connection


def sync_excel_to_database() -> int:
    excel_path = get_active_excel_path()
    if not excel_path.exists():
        raise FileNotFoundError(f"Excel dosyasi bulunamadi: {excel_path}")

    ensure_database_schema()
    workbook = openpyxl.load_workbook(excel_path)
    sheet = workbook.active

    conn = get_connection()
    cursor = conn.cursor()
    inserted = 0
    try:
        for row in sheet.iter_rows(min_row=2, values_only=True):
            name, photo_path = row
            if not name or not photo_path:
                continue

            normalized_name = name.strip()
            normalized_path = photo_path.strip()
            cursor.execute(
                "SELECT COUNT(*) FROM employees WHERE name = %s AND photo_path = %s",
                (normalized_name, normalized_path),
            )
            if cursor.fetchone()[0] > 0:
                continue

            cursor.execute(
                "INSERT INTO employees (name, photo_path) VALUES (%s, %s)",
                (normalized_name, normalized_path),
            )
            inserted += 1

        conn.commit()
        return inserted
    finally:
        cursor.close()
        conn.close()


if __name__ == "__main__":
    count = sync_excel_to_database()
    print(f"Veritabani senkronizasyonu tamamlandi. Eklenen satir: {count}")
