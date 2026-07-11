from __future__ import annotations

import shutil
import subprocess
import sys

import openpyxl
from flask import Flask, flash, redirect, render_template, request

from face_attendance.config import EXCEL_PATH, FACES_DIR, get_active_excel_path
from face_attendance.database import ensure_database_schema, get_connection, person_exists
from face_attendance.services.camera import list_camera_options

app = Flask(__name__)
app.secret_key = "face_app_secret_key"
_SCHEMA_READY = False


def run_project_command(*args: str, background: bool = False):
    command = [sys.executable, *args]
    if background:
        return subprocess.Popen(command)
    return subprocess.run(command, check=True, capture_output=True, text=True)


@app.before_request
def bootstrap_database():
    global _SCHEMA_READY
    if not _SCHEMA_READY:
        ensure_database_schema()
        _SCHEMA_READY = True


@app.route("/")
def index():
    employees = []
    attendances = []
    attendance_groups = []
    camera_options = list_camera_options()
    conn = None
    cursor = None

    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT DISTINCT name FROM employees ORDER BY name")
        employees = [row[0] for row in cursor.fetchall()]

        cursor.execute(
            """
            SELECT attendance.id, employees.name, employees.id, attendance.timestamp,
                   attendance.emotion_label, attendance.emotion_score
            FROM attendance
            JOIN employees ON attendance.employee_id = employees.id
            ORDER BY attendance.timestamp DESC
            """
        )
        attendances = cursor.fetchall()
    except Exception as exc:
        flash(f"Veritabani verileri alinamadi: {exc}", "error")
    finally:
        try:
            if cursor:
                cursor.close()
            if conn:
                conn.close()
        except Exception:
            pass

    grouped = {}
    for attendance_id, employee_name, employee_id, timestamp, emotion_label, emotion_score in attendances:
        key = employee_name
        if key not in grouped:
            grouped[key] = {
                "employee_id": employee_id,
                "name": employee_name,
                "latest_timestamp": timestamp,
                "latest_emotion_label": emotion_label,
                "latest_emotion_score": emotion_score,
                "records": [],
            }

        grouped[key]["records"].append(
            {
                "attendance_id": attendance_id,
                "timestamp": timestamp,
                "emotion_label": emotion_label,
                "emotion_score": emotion_score,
            }
        )

    for group in grouped.values():
        group["records"].sort(key=lambda item: item["timestamp"], reverse=True)
        latest_record = group["records"][0]
        group["latest_timestamp"] = latest_record["timestamp"]
        group["latest_emotion_label"] = latest_record["emotion_label"]
        group["latest_emotion_score"] = latest_record["emotion_score"]

    attendance_groups = sorted(
        grouped.values(),
        key=lambda item: item["latest_timestamp"],
        reverse=True,
    )

    return render_template(
        "index.html",
        employees=employees,
        user_count=len(employees),
        attendance_groups=attendance_groups,
        today_attendance_count=len(attendance_groups),
        camera_options=camera_options,
    )


@app.route("/add_person", methods=["POST"])
def add_person():
    name = (request.form.get("name") or "").strip()
    camera_index = _parse_camera_index(request.form.get("camera_index"))
    if not name:
        flash("Kullanici adi bos olamaz.", "error")
        return redirect("/")

    if person_exists(name):
        flash(f"'{name}' zaten sistemde kayitli.", "warning")
        return redirect("/")

    try:
        run_project_command("recognition.py", name, str(camera_index))
        flash(f"'{name}' icin yuz verisi toplandi.", "success")
    except subprocess.CalledProcessError as exc:
        detail = (exc.stderr or exc.stdout or str(exc)).strip()
        flash(f"Yuz verisi alinirken hata olustu: {detail}", "error")

    return redirect("/")


@app.route("/save_to_sql", methods=["POST"])
def save_to_sql():
    try:
        sync_result = run_project_command("save_sql.py")
        train_result = run_project_command("train.py")
        flash(sync_result.stdout.strip() or "Veriler SQL'e aktarildi.", "success")
        flash(train_result.stdout.strip() or "Model egitildi.", "success")
    except subprocess.CalledProcessError as exc:
        detail = exc.stderr or exc.stdout or str(exc)
        flash(f"Kayit veya egitim sirasinda hata olustu: {detail}", "error")

    return redirect("/")


@app.route("/start_recognition", methods=["POST"])
def start_recognition():
    camera_index = _parse_camera_index(request.form.get("camera_index"))
    try:
        run_project_command("recognitionStep2.py", str(camera_index), background=True)
        flash("Yuz tanima ve duygu analizi baslatildi.", "success")
    except Exception as exc:
        flash(f"Canli tanima baslatilamadi: {exc}", "error")
    return redirect("/")


@app.route("/delete_user", methods=["POST"])
def delete_user():
    name = (request.form.get("name") or "").strip()
    if not name:
        flash("Silinecek kullanici adi bos olamaz.", "error")
        return redirect("/")

    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM employees WHERE name = %s", (name,))
        employee_ids = [row[0] for row in cursor.fetchall()]

        for employee_id in employee_ids:
            cursor.execute("DELETE FROM faces WHERE employee_id = %s", (employee_id,))
            cursor.execute("DELETE FROM attendance WHERE employee_id = %s", (employee_id,))
            cursor.execute("DELETE FROM employees WHERE id = %s", (employee_id,))

        conn.commit()
        cursor.close()
        conn.close()

        person_folder = FACES_DIR / name
        if person_folder.exists():
            shutil.rmtree(person_folder)

        excel_path = get_active_excel_path()
        if excel_path.exists():
            workbook = openpyxl.load_workbook(excel_path)
            sheet = workbook.active
            rows_to_delete = [
                row_index
                for row_index in range(2, sheet.max_row + 1)
                if sheet.cell(row=row_index, column=1).value == name
            ]
            for offset, row_index in enumerate(rows_to_delete):
                sheet.delete_rows(row_index - offset)
            workbook.save(excel_path)

        flash(f"'{name}' kullanicisi ve bagli verileri silindi.", "success")
    except Exception as exc:
        flash(f"Silme islemi basarisiz: {exc}", "error")

    return redirect("/")


def _parse_camera_index(raw_value) -> int:
    try:
        return int(raw_value)
    except (TypeError, ValueError):
        return 0


if __name__ == "__main__":
    ensure_database_schema()
    app.run(debug=False)
