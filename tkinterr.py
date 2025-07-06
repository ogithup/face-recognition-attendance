import tkinter as tk
from tkinter import messagebox, filedialog
from tkcalendar import DateEntry
import subprocess
import os
import shutil
import mysql.connector
import openpyxl
from datetime import datetime
from common_paths import FACES_DIR, EXCEL_PATH, HAAR_ORIGINAL_PATH, HAAR_SAFE_PATH
from db_utils import is_person_in_db

# Klasörler ve dosyalar kontrol
os.makedirs(FACES_DIR, exist_ok=True)
os.makedirs(os.path.dirname(EXCEL_PATH), exist_ok=True)
if not os.path.exists(HAAR_SAFE_PATH):
    shutil.copyfile(HAAR_ORIGINAL_PATH, HAAR_SAFE_PATH)

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "Root1234!",
    "database": "github_web_db"
}

root = tk.Tk()
root.title("Face Recognition Attendance System")
root.geometry("600x700")
root.configure(bg="#f0f0f0")

total_users_label = tk.Label(root, text="", font=("Arial", 10, "bold"), bg="#f0f0f0")
total_users_label.pack(pady=2)

name_label = tk.Label(root, text="New Person Name:", font=("Arial", 12), bg="#f0f0f0")
name_label.pack(pady=5)
name_entry = tk.Entry(root, width=30)
name_entry.pack(pady=5)

def add_person():
    name = name_entry.get().strip()
    if not name:
        messagebox.showwarning("Warning", "Please enter a name.")
        return
    if is_person_in_db(name):
        messagebox.showinfo("Already Exists", f"{name} is already registered.")
        return
    try:
        subprocess.call(["python", "recognition.py", name])
        messagebox.showinfo("Success", f"Face data for {name} collected and saved to Excel.")
        refresh_user_list()
    except Exception as e:
        messagebox.showerror("Error", f"Failed to collect data.\n{e}")

def save_and_train():
    try:
        subprocess.call(["python", "save_sql.py"])
        subprocess.call(["python", "train.py"])
        messagebox.showinfo("Success", "Data saved to SQL and model trained.")
    except Exception as e:
        messagebox.showerror("Error", f"Save or training error.\n{e}")

def start_recognition():
    try:
        subprocess.Popen(["python", "recognitionStep2.py"])
        messagebox.showinfo("Started", "Face recognition started.")
    except Exception as e:
        messagebox.showerror("Error", f"Recognition could not start.\n{e}")

def delete_user_by_name(name):
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor(buffered=True)
        cursor.execute("SELECT id FROM employees WHERE name = %s", (name,))
        emp_ids = cursor.fetchall()
        if not emp_ids:
            messagebox.showinfo("Not Found", f"{name} not found in database.")
            conn.close()
            return

        for (emp_id,) in emp_ids:
            cursor.execute("DELETE FROM attendance WHERE employee_id = %s", (emp_id,))
            cursor.execute("DELETE FROM faces WHERE employee_id = %s", (emp_id,))
        cursor.execute("DELETE FROM employees WHERE name = %s", (name,))
        conn.commit()
        conn.close()

        # Foto klasörünü sil
        user_folder = os.path.join(FACES_DIR, name)
        if os.path.exists(user_folder):
            shutil.rmtree(user_folder)

        # Excel'den ilgili satırları da sil
        if os.path.exists(EXCEL_PATH):
            try:
                wb = openpyxl.load_workbook(EXCEL_PATH)
                sheet = wb.active
                rows_to_delete = []
                for row in range(2, sheet.max_row + 1):
                    cell_value = sheet.cell(row=row, column=1).value
                    if cell_value == name:
                        rows_to_delete.append(row)
                for index, row in enumerate(rows_to_delete):
                    sheet.delete_rows(row - index)
                wb.save(EXCEL_PATH)
            except Exception as e:
                print(f"⚠️ Excel temizleme hatası: {e}")

        messagebox.showinfo("Deleted", f"All records for {name} deleted.")
        refresh_user_list()

    except Exception as e:
        messagebox.showerror("Error", f"Error deleting user.\n{e}")


def export_to_excel():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        cursor.execute("""
            SELECT e.name, a.timestamp
            FROM attendance a
            JOIN employees e ON a.employee_id = e.id
            ORDER BY a.timestamp DESC
        """)
        records = cursor.fetchall()
        conn.close()

        filepath = filedialog.asksaveasfilename(defaultextension=".xlsx", filetypes=[("Excel files", "*.xlsx")])
        if not filepath:
            return

        wb = openpyxl.Workbook()
        sheet = wb.active
        sheet.append(["Name", "Timestamp"])
        for name, ts in records:
            sheet.append([name, ts.strftime('%Y-%m-%d %H:%M:%S')])
        wb.save(filepath)
        messagebox.showinfo("Exported", f"Attendance exported to {filepath}")
    except Exception as e:
        messagebox.showerror("Error", f"Export failed.\n{e}")

def show_attendance(name):
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor(buffered=True)
        cursor.execute("SELECT id FROM employees WHERE name = %s", (name,))
        ids = [row[0] for row in cursor.fetchall()]
        if not ids:
            messagebox.showinfo("Not Found", f"{name} not found.")
            return
        attendance_records = []
        for emp_id in ids:
            cursor.execute("""
                SELECT timestamp FROM attendance
                WHERE employee_id = %s
                ORDER BY timestamp DESC
            """, (emp_id,))
            attendance_records.extend(cursor.fetchall())
        conn.close()

        win = tk.Toplevel(root)
        win.title(f"{name} - Attendance History")
        win.geometry("400x400")
        tk.Label(win, text=f"{name} - Attendance History", font=("Arial", 12, "bold")).pack(pady=5)
        listbox = tk.Listbox(win, width=50, height=15)
        listbox.pack(padx=10, pady=5)
        if attendance_records:
            for record in sorted(attendance_records, reverse=True):
                listbox.insert(tk.END, record[0].strftime('%Y-%m-%d %H:%M:%S'))
        else:
            listbox.insert(tk.END, "No attendance found.")

        def filter_by_date():
            top = tk.Toplevel(win)
            top.title("Filter by Date")
            top.geometry("300x150")

            tk.Label(top, text="Select Date:").pack(pady=5)
            cal = DateEntry(top, width=12, background='darkblue', foreground='white', borderwidth=2, year=datetime.now().year)
            cal.pack(pady=5)

            def apply_filter():
                date_str = cal.get_date().strftime('%Y-%m-%d')
                filtered = [ts for ts in attendance_records if ts[0].strftime('%Y-%m-%d') == date_str]
                listbox.delete(0, tk.END)
                for ts in filtered:
                    listbox.insert(tk.END, ts[0].strftime('%Y-%m-%d %H:%M:%S'))

            tk.Button(top, text="Apply Filter", command=apply_filter).pack(pady=5)

        tk.Button(win, text="📅 Filter by Date", command=filter_by_date).pack(pady=5)

    except Exception as e:
        messagebox.showerror("Error", f"Error loading attendance.\n{e}")

def exit_app():
    root.destroy()

def refresh_user_list():
    for widget in user_frame.winfo_children():
        widget.destroy()
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor(buffered=True)
        cursor.execute("SELECT DISTINCT name FROM employees ORDER BY name")
        users = cursor.fetchall()
        cursor.execute("SELECT COUNT(DISTINCT name) FROM employees")
        total = cursor.fetchone()[0]
        conn.close()
        total_users_label.config(text=f"👥 Total Registered Users: {total}")
        for name_tuple in users:
            name = name_tuple[0]
            row = tk.Frame(user_frame, bg="#ffffff")
            row.pack(fill="x", pady=2, padx=10)
            tk.Label(row, text=name, width=20, anchor="w").pack(side="left")
            tk.Button(row, text="History", bg="blue", fg="white", command=lambda n=name: show_attendance(n)).pack(side="right", padx=2)
            tk.Button(row, text="Delete", bg="red", fg="white", command=lambda n=name: delete_user_by_name(n)).pack(side="right", padx=2)
    except Exception as e:
        messagebox.showerror("Database Error", f"Could not load users.\n{e}")

def auto_refresh():
    refresh_user_list()
    root.after(5000, auto_refresh)

# UI Butonları
tk.Button(root, text="👤 Add New Person", command=add_person, width=30).pack(pady=5)
tk.Button(root, text="💾 Save System", command=save_and_train, width=30).pack(pady=5)
tk.Button(root, text="🔍 Start Recognition", command=start_recognition, width=30).pack(pady=5)
tk.Button(root, text="📤 Export Attendance to Excel", command=export_to_excel, width=30).pack(pady=5)

tk.Label(root, text="📋 Registered Users:", font=("Arial", 12, "bold"), bg="#f0f0f0").pack(pady=10)
user_frame = tk.Frame(root, bg="#ffffff", relief="sunken", bd=1)
user_frame.pack(fill="both", expand=True, padx=20, pady=5)

refresh_user_list()
auto_refresh()

tk.Button(root, text="🔚 Exit", command=exit_app, width=30).pack(pady=10)
root.mainloop()
