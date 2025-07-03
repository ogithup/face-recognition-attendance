from flask import Flask, render_template, request, redirect, flash, jsonify
import subprocess
import os
import openpyxl
import mysql.connector
from datetime import datetime, date
import sys
import shutil
from common_paths import FACES_DIR, EXCEL_PATH, TRAINER_PATH, HAAR_ORIGINAL_PATH, HAAR_SAFE_PATH
from db_utils import is_person_in_db

app = Flask(__name__)
app.secret_key = "face_app_secret_key"

os.makedirs(FACES_DIR, exist_ok=True)
os.makedirs(os.path.dirname(EXCEL_PATH), exist_ok=True)

if not os.path.exists(HAAR_SAFE_PATH):
    shutil.copyfile(HAAR_ORIGINAL_PATH, HAAR_SAFE_PATH)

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

        unique_attendees = list({att[1] for att in attendance})

    except Exception as e:
        print("❌ Veritabanı hatası:", e)
        unique_attendees = []

    return render_template('index.html', employees=employees, attendances=attendance, unique_attendees=unique_attendees, user_count=len(employees))

@app.route('/get_attendance')
def get_attendance():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT attendance.id, employees.name, attendance.employee_id, attendance.timestamp
            FROM attendance
            JOIN employees ON attendance.employee_id = employees.id
            WHERE DATE(attendance.timestamp) = CURDATE()
            ORDER BY attendance.timestamp DESC
        """)
        rows = cursor.fetchall()
        conn.close()

        data = [{
            "sno": i + 1,
            "name": row[1],
            "id": row[2],
            "time": row[3].strftime('%Y-%m-%d %H:%M:%S')
        } for i, row in enumerate(rows)]

        return jsonify(data)
    
    except Exception as e:
        return jsonify([])

@app.route('/add_person', methods=['POST'])
def add_person():
    name = request.form['name'].strip()
    if not name:
        return redirect('/')

    if is_person_in_db(name):
        flash(f"⚠️ {name} zaten veritabanında kayıtlı!", "warning")
        return redirect('/')

    try:
        subprocess.call([
            "python", os.path.join(os.path.dirname(__file__), "recognition.py"), name
        ], creationflags=subprocess.CREATE_NEW_CONSOLE if sys.platform == "win32" else 0)
    except Exception as e:
        flash("❌ Kamera başlatılamadı!", "error")
        return redirect('/')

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

    flash(f"✅ {name} için yüz verisi kaydedildi.", "success")
    return redirect('/')

@app.route('/save_to_sql', methods=['POST'])
def save_to_sql():
    if not os.path.exists(EXCEL_PATH):
        flash("❌ Excel dosyası bulunamadı.", "error")
        return redirect('/')

    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        wb = openpyxl.load_workbook(EXCEL_PATH)
        sheet = wb.active

        if sheet.max_row < 2:
            flash("⚠️ Excel boş, kayıt yapılmadı.", "warning")
            return redirect('/')

        for row in sheet.iter_rows(min_row=2, values_only=True):
            name, photo_path = row
            if name and photo_path:
                if not is_person_in_db(name.strip()):
                    cursor.execute("INSERT INTO employees (name, photo_path) VALUES (%s, %s)",
                                   (name.strip(), photo_path.strip()))
                else:
                    flash(f"⚠️ {name.strip()} zaten kayıtlı. Atlandı.", "warning")

        conn.commit()
        conn.close()

        subprocess.call([
            "python", os.path.join(os.path.dirname(__file__), "train.py")
        ], creationflags=subprocess.CREATE_NEW_CONSOLE if sys.platform == "win32" else 0)

        flash("✅ Model eğitildi ve veriler kaydedildi.", "success")

    except Exception as e:
        flash("❌ SQL veya eğitim sırasında hata oluştu.", "error")

    return redirect('/')

@app.route('/start_recognition', methods=['POST'])
def start_recognition():
    try:
        subprocess.Popen([
            "python", os.path.join(os.path.dirname(__file__), "recognitionStep2.py")
        ], creationflags=subprocess.CREATE_NEW_CONSOLE if sys.platform == "win32" else 0)
        flash("🔍 Yüz tanıma başlatıldı.", "success")
    except Exception as e:
        flash("❌ Canlı tanıma başlatılamadı.", "error")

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

        flash(f"🗑️ {name} silindi.", "success")

    except Exception as e:
        flash("❌ Kullanıcı silme hatası oluştu.", "error")

    return redirect('/')

if __name__ == '__main__':
    app.run(debug=True)
