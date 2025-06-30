from flask import Flask, render_template, request, redirect
import subprocess
import os
import openpyxl
import mysql.connector
from datetime import datetime
import sys
import shutil
from common_paths import (
    FACES_DIR, EXCEL_PATH, TRAINER_PATH,
    HAAR_ORIGINAL_PATH, HAAR_SAFE_PATH
)

app = Flask(__name__)
# Gerekli klasörleri oluştur (ilk kullanım için güvenli)
os.makedirs(FACES_DIR, exist_ok=True)
os.makedirs(os.path.dirname(EXCEL_PATH), exist_ok=True)



# Haarcascade'ı güvenli klasöre kopyala
if not os.path.exists(HAAR_SAFE_PATH):
    shutil.copyfile(HAAR_ORIGINAL_PATH, HAAR_SAFE_PATH)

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

        cursor.execute("SELECT DISTINCT name FROM employees")
        employees = [row[0] for row in cursor.fetchall()]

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
        print("❌ Veritabanı hatası:", e)

    return render_template('index.html', employees=employees, attendances=attendance, user_count=len(employees))

@app.route('/add_person', methods=['POST'])
def add_person():
    name = request.form['name'].strip()
    if not name:
        return redirect('/')

    try:
        subprocess.call([
            "python", os.path.join(os.path.dirname(__file__), "recognition.py"), name
        ], creationflags=subprocess.CREATE_NEW_CONSOLE if sys.platform == "win32" else 0)
    except Exception as e:
        print("❌ Kamera hatası:", e)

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
        return redirect('/')

    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        wb = openpyxl.load_workbook(EXCEL_PATH)
        sheet = wb.active

        if sheet.max_row < 2:
            return redirect('/')

        for row in sheet.iter_rows(min_row=2, values_only=True):
            name, photo_path = row
            if name and photo_path:
                cursor.execute("INSERT INTO employees (name, photo_path) VALUES (%s, %s)",
                               (name.strip(), photo_path.strip()))

        conn.commit()
        conn.close()

        subprocess.call([
            "python", os.path.join(os.path.dirname(__file__), "train.py")
        ], creationflags=subprocess.CREATE_NEW_CONSOLE if sys.platform == "win32" else 0)

        print("✅ Model eğitildi ve veriler kaydedildi.")

    except Exception as e:
        print("❌ SQL veya eğitim hatası:", e)

    return redirect('/')

@app.route('/start_recognition', methods=['POST'])
def start_recognition():
    try:
        subprocess.Popen([
            "python", os.path.join(os.path.dirname(__file__), "recognitionStep2.py")
        ], creationflags=subprocess.CREATE_NEW_CONSOLE if sys.platform == "win32" else 0)
    except Exception as e:
        print("❌ Canlı tanıma başlatılamadı:", e)

    return redirect('/')

@app.route('/delete_user', methods=['POST'])
def delete_user():
    name = request.form.get('name', '').strip()
    if not name:
        return redirect('/')

    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()

        cursor.execute("""
            DELETE FROM attendance 
            WHERE employee_id IN (SELECT id FROM employees WHERE name = %s)
        """, (name,))
        cursor.execute("DELETE FROM employees WHERE name = %s", (name,))
        conn.commit()
        conn.close()

        user_folder = os.path.join(FACES_DIR, name)
        if os.path.exists(user_folder):
            shutil.rmtree(user_folder)
            print(f"🗑️ {name} klasörü silindi.")

    except Exception as e:
        print("❌ Kullanıcı silme hatası:", e)

    return redirect('/')

if __name__ == '__main__':
    app.run(debug=True)
