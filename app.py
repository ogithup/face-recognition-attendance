from flask import Flask, render_template, request, redirect
import subprocess
import os
import openpyxl
import mysql.connector
from datetime import datetime

# Flask uygulaması ve gerekli kütüphaneler

app = Flask(__name__)

BASE_DIR = r"C:\Users\OUZ~1\Desktop\project3"
FACES_DIR = os.path.join(BASE_DIR, "faces")
EXCEL_PATH = os.path.join(BASE_DIR, "employees.xlsx")
DB_CONFIG = {
    "host": "localhost",
    "user": "root_user",
    "password": "Root1234!",
    "database": "face_web_db"
}



@app.route('/')
def index():
    employees = []
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        cursor.execute("SELECT id, name, created_at FROM employees")
        employees = cursor.fetchall()
        conn.close()
    except:
        pass
    return render_template('index.html', employees=employees)

@app.route('/add_person', methods=['POST']) # recognition.py'den çağrılır
def add_person():
    name = request.form['name'].strip()
    if not name:
        return redirect('/')

    subprocess.call(["python", os.path.join(BASE_DIR, "recognition.py"), name])

    # excel'e kaydet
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

@app.route('/save_to_sql', methods=['POST']) # train.py'den çağrılır
def save_to_sql():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        wb = openpyxl.load_workbook(EXCEL_PATH)
        sheet = wb.active

        for row in sheet.iter_rows(min_row=2, values_only=True):
            name, photo_path = row
            cursor.execute("INSERT INTO employees (name, photo_path) VALUES (%s, %s)", (name.strip(), photo_path.strip()))

        conn.commit()
        conn.close()
        subprocess.call(["python", os.path.join(BASE_DIR, "train.py")])
    except Exception as e:
        print("DB Error:", e)
    return redirect('/')

@app.route('/start_recognition', methods=['POST']) # recognitionStep2.py'den çağrılır
def start_recognition():
    subprocess.Popen(["python", os.path.join(BASE_DIR, "recognitionStep2.py")])
    return redirect('/')

if __name__ == '__main__':
    app.run(debug=True)