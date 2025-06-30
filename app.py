from flask import Flask, render_template, request, redirect
import subprocess
import os
import openpyxl
import mysql.connector
from datetime import datetime
import sys
import tempfile
import shutil

app = Flask(__name__)

# Geçici yollar
TEMP_DIR = tempfile.gettempdir()
FACES_DIR = os.path.join(TEMP_DIR, "faces_temp")
EXCEL_PATH = os.path.join(TEMP_DIR, "employees_temp.xlsx")
HAAR_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "haarcascade_frontalface_default.xml")
HAAR_TEMP_PATH = os.path.join(TEMP_DIR, "haarcascade_safe.xml")
TRAINER_PATH = os.path.join(TEMP_DIR, "trainer_safe.yml")

# Veritabanı ayarları
DB_CONFIG = {
    "host": "localhost",
    "user": "root_user",
    "password": "Root1234!",
    "database": "github_web_db"
}

@app.route('/')
def index():
    employees, attendance = [], []
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()

        # Kullanıcı adlarını benzersiz olarak al
        cursor.execute("SELECT DISTINCT name FROM employees")
        employees = [row[0] for row in cursor.fetchall()]

        # Günlük yoklama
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

    return render_template('index.html',
                           employees=employees,
                           attendances=attendance,
                           user_count=len(employees))

@app.route('/add_person', methods=['POST'])
def add_person():
    name = request.form['name'].strip()
    if not name:
        print("⚠️ Boş isim girildi.")
        return redirect('/')

    try:
        subprocess.call([
            "python", os.path.join(os.path.dirname(__file__), "recognition.py"), name
        ], creationflags=subprocess.CREATE_NEW_CONSOLE if sys.platform == "win32" else 0)
    except Exception as e:
        print("❌ Kamera başlatılamadı:", e)

    person_folder = os.path.join(FACES_DIR, name)
    if os.path.exists(person_folder) and os.listdir(person_folder):
        wb = openpyxl.Workbook()
        sheet = wb.active
        sheet.append(["name", "photo_path"])

        for filename in os.listdir(person_folder):
            if filename.lower().endswith(('.jpg', '.jpeg', '.png')):
                path = os.path.join(person_folder, filename)
                sheet.append([name, path])

        wb.save(EXCEL_PATH)

    return redirect('/')

@app.route('/save_to_sql', methods=['POST'])
def save_to_sql():
    if not os.path.exists(EXCEL_PATH):
        print("❌ Excel dosyası bulunamadı!")
        return redirect('/')

    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        wb = openpyxl.load_workbook(EXCEL_PATH)
        sheet = wb.active

        if sheet.max_row < 2:
            print("❌ Excel dosyası boş. Kayıt yok.")
            return redirect('/')

        for row in sheet.iter_rows(min_row=2, values_only=True):
            name, photo_path = row
            if not name or not photo_path:
                continue
            cursor.execute("INSERT INTO employees (name, photo_path) VALUES (%s, %s)",
                           (name.strip(), photo_path.strip()))

        conn.commit()
        conn.close()
        print("✅ SQL aktarımı tamamlandı.")

        subprocess.call([
            "python", os.path.join(os.path.dirname(__file__), "train.py")
        ], creationflags=subprocess.CREATE_NEW_CONSOLE if sys.platform == "win32" else 0)

    except Exception as e:
        print("❌ DB veya Eğitim Hatası:", e)

    return redirect('/')

@app.route('/start_recognition', methods=['POST'])
def start_recognition():
    try:
        subprocess.Popen([
            "python", os.path.join(os.path.dirname(__file__), "recognitionStep2.py")
        ], creationflags=subprocess.CREATE_NEW_CONSOLE if sys.platform == "win32" else 0)
    except Exception as e:
        print("❌ Tanıma başlatılamadı:", e)

    return redirect('/')

# ❌ Kullanıcı silme
@app.route('/delete_user', methods=['POST'])
def delete_user():
    name = request.form.get('name', '').strip()
    if not name:
        print("❌ Silinecek isim alınamadı.")
        return redirect('/')

    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()

        # Önce attendance verilerini sil
        cursor.execute("""
            DELETE FROM attendance 
            WHERE employee_id IN (SELECT id FROM employees WHERE name = %s)
        """, (name,))

        # Sonra employees tablosundan sil
        cursor.execute("DELETE FROM employees WHERE name = %s", (name,))
        conn.commit()
        conn.close()
        print(f"🗑️ Kullanıcı silindi: {name}")

        # 🔥 Fotoğraf klasörünü sil
        user_folder = os.path.join(FACES_DIR, name)
        if os.path.exists(user_folder):
            shutil.rmtree(user_folder)
            print(f"📁 {name} klasörü silindi.")

    except Exception as e:
        print("❌ Kullanıcı silme hatası:", e)

    return redirect('/')


if __name__ == '__main__':
    app.run(debug=True)
