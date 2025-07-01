# ✅ save_sql.py
import mysql.connector
import openpyxl
import os
from common_paths import EXCEL_PATH
from db_utils import is_person_in_db

if not os.path.exists(EXCEL_PATH):
    print(f"❌ Excel dosyası bulunamadı: {EXCEL_PATH}")
    exit()

wb = openpyxl.load_workbook(EXCEL_PATH)
sheet = wb.active

try:
    conn = mysql.connector.connect(
        host="localhost",
        user="root_user",
        password="Root1234!",
        database="github_web_db"
    )
    cursor = conn.cursor()

    for row in sheet.iter_rows(min_row=2, values_only=True):
        name, photo_path = row
        if name and photo_path:
            if not is_person_in_db(name.strip()):
                sql = "INSERT INTO employees (name, photo_path) VALUES (%s, %s)"
                cursor.execute(sql, (name.strip(), photo_path.strip()))
            else:
                print(f"⚠️ {name.strip()} zaten kayıtlı. Atlandı.")

    conn.commit()
    print("✅ Excel verileri başarıyla SQL veritabanına aktarıldı.")

except Exception as e:
    print(f"❌ Veritabanı hatası: {e}")

finally:
    if conn.is_connected():
        conn.close()