# save_sql_from_temp.py (Temp'teki Excel'i SQL'e kaydeden script)
import mysql.connector
import openpyxl
import os
import tempfile

# Temp Excel dosyası

excel_path = os.path.join(tempfile.gettempdir(), "employees_temp.xlsx")

# Excel verilerini oku
wb = openpyxl.load_workbook(excel_path)
sheet = wb.active

# Veritabanı bağlantısı
conn = mysql.connector.connect(
    host="localhost",
    user="root_user",
    password="Root1234!",
    database="github_web_db"
)
cursor = conn.cursor()

for row in sheet.iter_rows(min_row=2, values_only=True):
    name, photo_path = row
    sql = "INSERT INTO employees (name, photo_path) VALUES (%s, %s)"
    cursor.execute(sql, (name.strip(), photo_path.strip()))

conn.commit()
conn.close()
print("\n✅ Excel verileri başarıyla SQL veritabanına aktarıldı.")