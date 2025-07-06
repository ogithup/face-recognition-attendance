# ✅ save_sql.py
import mysql.connector
import openpyxl
import os
from common_paths import EXCEL_PATH

if not os.path.exists(EXCEL_PATH):
    print(f"❌ Excel dosyası bulunamadı: {EXCEL_PATH}")
    exit()

wb = openpyxl.load_workbook(EXCEL_PATH)
sheet = wb.active

try:
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="Root1234!",
        database="github_web_db"
    )
    cursor = conn.cursor()

    for row in sheet.iter_rows(min_row=2, values_only=True):
        name, photo_path = row
        if name and photo_path:
            name = name.strip()
            photo_path = photo_path.strip()

            # Bu fotoğraf zaten kayıtlı mı?
            cursor.execute("SELECT COUNT(*) FROM employees WHERE name = %s AND photo_path = %s", (name, photo_path))
            if cursor.fetchone()[0] == 0:
                cursor.execute("INSERT INTO employees (name, photo_path) VALUES (%s, %s)", (name, photo_path))
            else:
                print(f"⚠️ Zaten kayıtlı: {name} - {photo_path}")

    conn.commit()
    print("✅ Excel verileri başarıyla SQL veritabanına aktarıldı.")

except Exception as e:
    print(f"❌ Veritabanı hatası: {e}")

finally:
    if conn.is_connected():
        conn.close()
