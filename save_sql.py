import mysql.connector
import openpyxl

# Excel dosyasının yolu
excel_path = r"C:\Users\OUZ~1\Desktop\project3\employees.xlsx"

# 2. Oluşturulan Excel'den veriyi SQL'e aktar
wb = openpyxl.load_workbook(excel_path)
sheet = wb.active

# Veritabanı bağlantısı
conn = mysql.connector.connect(
    host="localhost",
    user="root_user",
    password="Root1234!",
    database="face_web_db"  # Veritabanı adını güncelledim
)
cursor = conn.cursor()

for row in sheet.iter_rows(min_row=2, values_only=True):
    name, photo_path = row
    sql = "INSERT INTO employees (name, photo_path) VALUES (%s, %s)"
    cursor.execute(sql, (name.strip(), photo_path.strip()))

conn.commit()
conn.close()
print("\n✅ Excel verileri başarıyla SQL veritabanına aktarıldı.")
