from __future__ import annotations

import shutil
import subprocess
import sys
import tkinter as tk
from tkinter import ttk
from datetime import datetime
from tkinter import filedialog, messagebox

import openpyxl
from tkcalendar import DateEntry

from face_attendance.config import EXCEL_PATH, FACES_DIR, get_active_excel_path
from face_attendance.database import ensure_database_schema, get_connection, person_exists
from face_attendance.services.camera import list_camera_options

ensure_database_schema()

root = tk.Tk()
root.title("Face Recognition Attendance System")
root.geometry("700x760")
root.configure(bg="#f5f7fa")

camera_options = list_camera_options()
camera_index_map = {option["label"]: option["value"] for option in camera_options}

total_users_label = tk.Label(root, text="", font=("Arial", 10, "bold"), bg="#f5f7fa")
total_users_label.pack(pady=4)

name_label = tk.Label(root, text="Yeni Kisi Adi:", font=("Arial", 12), bg="#f5f7fa")
name_label.pack(pady=5)
name_entry = tk.Entry(root, width=32)
name_entry.pack(pady=5)
camera_label = tk.Label(root, text="Kamera Sec:", font=("Arial", 12), bg="#f5f7fa")
camera_label.pack(pady=5)
camera_selector = ttk.Combobox(root, values=list(camera_index_map.keys()), state="readonly", width=29)
camera_selector.pack(pady=5)
if camera_options:
    camera_selector.set(camera_options[0]["label"])


def run_project_command(*args: str, background: bool = False):
    command = [sys.executable, *args]
    if background:
        return subprocess.Popen(command)
    return subprocess.run(command, check=True, capture_output=True, text=True)


def get_selected_camera_index() -> int:
    selected_label = camera_selector.get()
    return camera_index_map.get(selected_label, 0)


def add_person():
    name = name_entry.get().strip()
    if not name:
        messagebox.showwarning("Uyari", "Lutfen bir isim girin.")
        return
    if person_exists(name):
        messagebox.showinfo("Kayitli", f"{name} zaten sistemde kayitli.")
        return
    try:
        run_project_command("recognition.py", name, str(get_selected_camera_index()))
        messagebox.showinfo("Basarili", f"{name} icin yuz verisi toplandi.")
        refresh_user_list()
    except subprocess.CalledProcessError as exc:
        detail = (exc.stderr or exc.stdout or str(exc)).strip()
        messagebox.showerror("Hata", f"Veri toplama basarisiz.\n{detail}")


def save_and_train():
    try:
        run_project_command("save_sql.py")
        run_project_command("train.py")
        messagebox.showinfo("Basarili", "Veriler SQL'e kaydedildi ve model egitildi.")
    except subprocess.CalledProcessError as exc:
        detail = (exc.stderr or exc.stdout or str(exc)).strip()
        messagebox.showerror("Hata", f"Kayit veya egitim hatasi.\n{detail}")


def start_recognition():
    try:
        run_project_command("recognitionStep2.py", str(get_selected_camera_index()), background=True)
        messagebox.showinfo("Baslatildi", "Yuz tanima ve duygu analizi baslatildi.")
    except Exception as exc:
        messagebox.showerror("Hata", f"Canli tanima baslatilamadi.\n{exc}")


def delete_user_by_name(name):
    try:
        conn = get_connection()
        cursor = conn.cursor(buffered=True)
        cursor.execute("SELECT id FROM employees WHERE name = %s", (name,))
        employee_ids = cursor.fetchall()
        if not employee_ids:
            messagebox.showinfo("Bulunamadi", f"{name} veritabaninda bulunamadi.")
            cursor.close()
            conn.close()
            return

        for (employee_id,) in employee_ids:
            cursor.execute("DELETE FROM attendance WHERE employee_id = %s", (employee_id,))
            cursor.execute("DELETE FROM faces WHERE employee_id = %s", (employee_id,))
        cursor.execute("DELETE FROM employees WHERE name = %s", (name,))
        conn.commit()
        cursor.close()
        conn.close()

        user_folder = FACES_DIR / name
        if user_folder.exists():
            shutil.rmtree(user_folder)

        excel_path = get_active_excel_path()
        if excel_path.exists():
            workbook = openpyxl.load_workbook(excel_path)
            sheet = workbook.active
            rows_to_delete = []
            for row_index in range(2, sheet.max_row + 1):
                if sheet.cell(row=row_index, column=1).value == name:
                    rows_to_delete.append(row_index)
            for offset, row_index in enumerate(rows_to_delete):
                sheet.delete_rows(row_index - offset)
            workbook.save(excel_path)

        messagebox.showinfo("Silindi", f"{name} icin tum kayitlar silindi.")
        refresh_user_list()
    except Exception as exc:
        messagebox.showerror("Hata", f"Kullanici silinemedi.\n{exc}")


def export_to_excel():
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT e.name, a.timestamp, a.emotion_label, a.emotion_score
            FROM attendance a
            JOIN employees e ON a.employee_id = e.id
            ORDER BY a.timestamp DESC
            """
        )
        records = cursor.fetchall()
        cursor.close()
        conn.close()

        filepath = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Excel files", "*.xlsx")],
        )
        if not filepath:
            return

        workbook = openpyxl.Workbook()
        sheet = workbook.active
        sheet.append(["Name", "Timestamp", "Emotion", "Emotion Score"])
        for name, timestamp, emotion_label, emotion_score in records:
            sheet.append(
                [
                    name,
                    timestamp.strftime("%Y-%m-%d %H:%M:%S"),
                    emotion_label or "-",
                    f"{(emotion_score or 0) * 100:.1f}%",
                ]
            )
        workbook.save(filepath)
        messagebox.showinfo("Aktarildi", f"Yoklama verisi aktarildi: {filepath}")
    except Exception as exc:
        messagebox.showerror("Hata", f"Excel aktarimi basarisiz.\n{exc}")


def show_attendance(name):
    try:
        conn = get_connection()
        cursor = conn.cursor(buffered=True)
        cursor.execute("SELECT id FROM employees WHERE name = %s", (name,))
        ids = [row[0] for row in cursor.fetchall()]
        if not ids:
            cursor.close()
            conn.close()
            messagebox.showinfo("Bulunamadi", f"{name} bulunamadi.")
            return

        attendance_records = []
        for employee_id in ids:
            cursor.execute(
                """
                SELECT timestamp, emotion_label, emotion_score
                FROM attendance
                WHERE employee_id = %s
                ORDER BY timestamp DESC
                """,
                (employee_id,),
            )
            attendance_records.extend(cursor.fetchall())

        attendance_records = sorted(attendance_records, key=lambda row: row[0], reverse=True)

        cursor.close()
        conn.close()

        win = tk.Toplevel(root)
        win.title(f"{name} - Attendance History")
        win.geometry("520x420")
        tk.Label(win, text=f"{name} - Attendance History", font=("Arial", 12, "bold")).pack(pady=5)
        listbox = tk.Listbox(win, width=70, height=16)
        listbox.pack(padx=10, pady=5)
        if attendance_records:
            for timestamp, emotion_label, emotion_score in attendance_records:
                score_text = f"{(emotion_score or 0) * 100:.1f}%"
                listbox.insert(
                    tk.END,
                    f"{timestamp.strftime('%Y-%m-%d %H:%M:%S')} | {emotion_label or '-'} | {score_text}",
                )
        else:
            listbox.insert(tk.END, "Attendance kaydi bulunamadi.")

        def filter_by_date():
            top = tk.Toplevel(win)
            top.title("Tarihe Gore Filtrele")
            top.geometry("300x150")

            tk.Label(top, text="Tarih secin:").pack(pady=5)
            calendar = DateEntry(
                top,
                width=12,
                background="darkblue",
                foreground="white",
                borderwidth=2,
                year=datetime.now().year,
            )
            calendar.pack(pady=5)

            def apply_filter():
                selected_date = calendar.get_date().strftime("%Y-%m-%d")
                filtered = [
                    row for row in attendance_records if row[0].strftime("%Y-%m-%d") == selected_date
                ]
                listbox.delete(0, tk.END)
                for timestamp, emotion_label, emotion_score in filtered:
                    listbox.insert(
                        tk.END,
                        f"{timestamp.strftime('%Y-%m-%d %H:%M:%S')} | {emotion_label or '-'} | {(emotion_score or 0) * 100:.1f}%",
                    )

            tk.Button(top, text="Filtreyi Uygula", command=apply_filter).pack(pady=5)

        tk.Button(win, text="Tarihe Gore Filtrele", command=filter_by_date).pack(pady=5)
    except Exception as exc:
        messagebox.showerror("Hata", f"Attendance gecmisi yuklenemedi.\n{exc}")


def exit_app():
    root.destroy()


def refresh_user_list():
    for widget in user_frame.winfo_children():
        widget.destroy()
    try:
        conn = get_connection()
        cursor = conn.cursor(buffered=True)
        cursor.execute("SELECT DISTINCT name FROM employees ORDER BY name")
        users = cursor.fetchall()
        cursor.execute("SELECT COUNT(DISTINCT name) FROM employees")
        total = cursor.fetchone()[0]
        cursor.close()
        conn.close()

        total_users_label.config(text=f"Toplam Kayitli Kullanici: {total}")
        for (name,) in users:
            row = tk.Frame(user_frame, bg="#ffffff")
            row.pack(fill="x", pady=2, padx=10)
            tk.Label(row, text=name, width=22, anchor="w").pack(side="left")
            tk.Button(
                row,
                text="Gecmis",
                bg="#1d4ed8",
                fg="white",
                command=lambda n=name: show_attendance(n),
            ).pack(side="right", padx=2)
            tk.Button(
                row,
                text="Sil",
                bg="#dc2626",
                fg="white",
                command=lambda n=name: delete_user_by_name(n),
            ).pack(side="right", padx=2)
    except Exception as exc:
        messagebox.showerror("Veritabani Hatasi", f"Kullanicilar yuklenemedi.\n{exc}")


def auto_refresh():
    refresh_user_list()
    root.after(5000, auto_refresh)


tk.Button(root, text="Yeni Kisi Ekle", command=add_person, width=30).pack(pady=5)
tk.Button(root, text="Sistemi Kaydet ve Egit", command=save_and_train, width=30).pack(pady=5)
tk.Button(root, text="Yuz Tanima Baslat", command=start_recognition, width=30).pack(pady=5)
tk.Button(root, text="Attendance Excel Aktar", command=export_to_excel, width=30).pack(pady=5)

tk.Label(root, text="Kayitli Kullanicilar", font=("Arial", 12, "bold"), bg="#f5f7fa").pack(pady=10)
user_frame = tk.Frame(root, bg="#ffffff", relief="sunken", bd=1)
user_frame.pack(fill="both", expand=True, padx=20, pady=5)

refresh_user_list()
auto_refresh()

tk.Button(root, text="Cikis", command=exit_app, width=30).pack(pady=10)
root.mainloop()
