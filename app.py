# ✅ app.py (stabil, Popen destekli)
from flask import Flask, render_template, request, redirect, flash
import subprocess
import os
import shutil
import mysql.connector
from common_paths import FACES_DIR, EXCEL_PATH, TRAINER_PATH
from db_utils import is_person_in_db

app = Flask(__name__)
app.secret_key = "face_app_secret_key"

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "Root1234!",
    "database": "github_web_db"
}

@app.route("/")
def index():
    employees = []
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        cursor.execute("SELECT DISTINCT name FROM employees")
        employees = sorted(set(row[0] for row in cursor.fetchall()))
        conn.close()
    except Exception as e:
        flash(f"❌ Veritabanı hatası: {e}", "error")

    attendances = []
    unique_attendees = set()
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        cursor.execute("""
            SELECT attendance.id, employees.name, employees.id, attendance.timestamp
            FROM attendance
            JOIN employees ON attendance.employee_id = employees.id
            ORDER BY attendance.timestamp DESC
        """)
        attendances = cursor.fetchall()
        conn.close()
        unique_attendees = list(set([att[1] for att in attendances]))
    except Exception as e:
        flash(f"⚠️ Katılım verileri alınamadı: {e}", "warning")

    return render_template("index.html",
                           employees=employees,
                           user_count=len(employees),
                           attendances=attendances,
                           unique_attendees=unique_attendees)

@app.route("/add_person", methods=["POST"])
def add_person():
    name = request.form.get("name")
    if not name:
        flash("❌ Kullanıcı adı boş olamaz.", "error")
        return redirect("/")

    if is_person_in_db(name):
        flash(f"⚠️ '{name}' zaten sistemde kayıtlı.", "warning")
        return redirect("/")

    try:
        subprocess.run(["python", "recognition.py", name], check=True)
        flash(f"✅ '{name}' başarıyla eklendi. Şimdi veritabanına kaydedebilirsin.", "success")
    except subprocess.CalledProcessError as e:
        flash(f"❌ Yüz verisi alınırken hata oluştu: {e}", "error")

    return redirect("/")

@app.route("/save_to_sql", methods=["POST"])
def save_to_sql():
    if not os.path.exists(EXCEL_PATH):
        flash("❌ Excel dosyası bulunamadı. Önce kişi ekleyin.", "error")
        return redirect("/")

    try:
        subprocess.run(["python", "save_sql.py"], check=True)
        flash("✅ Veriler başarıyla SQL'e aktarıldı.", "success")
    except subprocess.CalledProcessError as e:
        flash(f"❌ SQL aktarımında hata oluştu: {e}", "error")

    try:
        subprocess.run(["python", "train.py"], check=True)
        flash("✅ Yüz tanıma modeli başarıyla eğitildi.", "success")
    except subprocess.CalledProcessError as e:
        flash(f"❌ Model eğitimi sırasında hata oluştu: {e}", "error")

    return redirect("/")

@app.route("/start_recognition", methods=["POST"])
def start_recognition():
    try:
        # ⚠️ Popen sayesinde Flask donmaz
        subprocess.Popen(["python", "recognitionStep2.py"])
        flash("📷 Yüz tanıma başlatıldı. Yeni pencerede açıldı.", "success")
    except Exception as e:
        flash(f"❌ Yüz tanıma başlatılamadı: {e}", "error")
    return redirect("/")

@app.route("/delete_user", methods=["POST"])
def delete_user():
    name = request.form.get("name")
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()

        # İlgili tüm employee_id'leri al ve sil
        cursor.execute("SELECT id FROM employees WHERE name = %s", (name,))
        ids = [row[0] for row in cursor.fetchall()]

        for emp_id in ids:
            cursor.execute("DELETE FROM faces WHERE employee_id = %s", (emp_id,))
            cursor.execute("DELETE FROM attendance WHERE employee_id = %s", (emp_id,))
            cursor.execute("DELETE FROM employees WHERE id = %s", (emp_id,))

        conn.commit()
        conn.close()

        # 📂 Fotoğraf klasörünü sil
        person_folder = os.path.join(FACES_DIR, name)
        if os.path.exists(person_folder):
            shutil.rmtree(person_folder)

        # 📄 Excel'den ilgili kullanıcı satırlarını sil
        if os.path.exists(EXCEL_PATH):
            import openpyxl
            wb = openpyxl.load_workbook(EXCEL_PATH)
            sheet = wb.active
            rows_to_delete = []

            for row in range(2, sheet.max_row + 1):
                if sheet.cell(row=row, column=1).value == name:
                    rows_to_delete.append(row)

            for i, row in enumerate(rows_to_delete):
                sheet.delete_rows(row - i)

            wb.save(EXCEL_PATH)

        flash(f"🗑️ '{name}' adlı kullanıcı ve tüm verileri silindi.", "success")

    except Exception as e:
        flash(f"❌ Silme işlemi başarısız: {e}", "error")

    return redirect("/")


if __name__ == "__main__":
    # debug=False yapıldı, çünkü debug=True fazla yeniden başlatır
    app.run(debug=False)
