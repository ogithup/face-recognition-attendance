from flask import Flask, render_template, request, redirect
import subprocess
import os
import openpyxl
import mysql.connector
from datetime import datetime
import sys

app = Flask(__name__)

# Dinamik proje yolu
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FACES_DIR = os.path.join(BASE_DIR, "faces")
EXCEL_PATH = os.path.join(BASE_DIR, "employees.xlsx")

# Veritabanı ayarları
DB_CONFIG = {
    "host": "localhost",
    "user": "root_user",
    "password": "Root1234!",
    "database": "face_web_db"
}

# Ana sayfa
@app.route('/')
def index():
    employees = []
    attendance = []
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()

        cursor.execute("SELECT id, name, created_at FROM employees")
        employees = cursor.fetchall()

        cursor.execute("""
            SELECT attendance.id, employees.name, attendance.employee_id, attendance.timestamp
            FROM attendance
            JOIN employees ON attendance.employee_id = employees.id
            WHERE DATE(attendance.timestamp) = CURDATE()
            ORDER BY attendance.timestamp DESC
        """)
        attendance = cursor.fetchall()
        conn.close()
    except Exception as e:
        print("Veritabanı Hatası:", e)

    return render_template('index.html', employees=employees, attendance=attendance)

# Yeni kişi ekleme ve yüz verisi toplama
@app.route('/add_person', methods=['POST'])
def add_person():
    name = request.form['name'].strip()
    if not name:
        print("⚠️ Boş isim girildi.")
        return redirect('/')

    try:
        # Kamera penceresini ayrı terminalde aç
        subprocess.call(
            ["python", os.path.join(BASE_DIR, "recognition.py"), name],
            creationflags=subprocess.CREATE_NEW_CONSOLE if sys.platform == "win32" else 0
        )
    except Exception as e:
        print("❌ Kamera başlatılamadı:", e)

    # Excel'e fotoğraf yollarını kaydet
    person_folder = os.path.join(FACES_DIR, name)
    if os.path.exists(person_folder):
        wb = openpyxl.Workbook()
        sheet = wb.active
        sheet.append(["name", "photo_path"])

        for filename in os.listdir(person_folder):
            if filename.lower().endswith(('.jpg', '.jpeg', '.png')):
                path = os.path.join(person_folder, filename)
                sheet.append([name, path])

        wb.save(EXCEL_PATH)

    return redirect('/')

# Excel'den SQL'e aktar ve modeli eğit
@app.route('/save_to_sql', methods=['POST'])
def save_to_sql():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        wb = openpyxl.load_workbook(EXCEL_PATH)
        sheet = wb.active

        for row in sheet.iter_rows(min_row=2, values_only=True):
            name, photo_path = row
            cursor.execute("INSERT INTO employees (name, photo_path) VALUES (%s, %s)",
                           (name.strip(), photo_path.strip()))

        conn.commit()
        conn.close()

        # Modeli eğit
        subprocess.call(
            ["python", os.path.join(BASE_DIR, "train.py")],
            creationflags=subprocess.CREATE_NEW_CONSOLE if sys.platform == "win32" else 0
        )

    except Exception as e:
        print("❌ DB Hatası:", e)

    return redirect('/')

# Tanıma başlat (canlı)
@app.route('/start_recognition', methods=['POST'])
def start_recognition():
    try:
        subprocess.Popen(
            ["python", os.path.join(BASE_DIR, "recognitionStep2.py")],
            creationflags=subprocess.CREATE_NEW_CONSOLE if sys.platform == "win32" else 0
        )
    except Exception as e:
        print("❌ Tanıma başlatılamadı:", e)

    return redirect('/')

if __name__ == '__main__':
    app.run(debug=True)
