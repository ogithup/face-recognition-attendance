# 👤 Face Recognition Attendance System (Python + OpenCV + MySQL)

A complete facial recognition-based attendance system using **Python**, **OpenCV**, **MySQL**, and **Tkinter/Flask**. Users can be registered via webcam, trained with an LBPH model, and recognized in real time. Both **GUI (Tkinter)** and **web interface (Flask)** versions are supported.

---

## 🔄 Recent Updates (July 6, 2025)

* ✅ Tkinter and Flask GUI support (interchangeable)
* ✅ `excel_to_sql.py` REMOVED — image logging now integrated into `recognition.py`
* ✅ Rewritten `train.py`: faster, cleaner training with SQL-based face data
* ✅ Auto-clean of deleted users (DB + Excel + face folder + trainer model)
* ✅ Excel regenerated every new user session (from remaining image folders)
* ✅ Prevents multiple attendance logs per person per day
* ✅ Popen-enabled `recognitionStep2.py` avoids UI freeze in Flask

---

## 📁 File Structure

```plaintext
face-recognition-attendance/
├── tkinterr.py             # Tkinter GUI interface
├── app.py                  # Flask web interface
├── recognition.py          # Capture face images and update Excel
├── train.py                # Train LBPH face recognizer from DB
├── save_sql.py             # Save user+photo path to MySQL from Excel
├── recognitionStep2.py     # Real-time face recognition and attendance logging
├── db_utils.py             # Reusable DB helper functions
├── common_paths.py         # Path configs (Excel, faces, trainer, etc.)
├── haarcascade_frontalface_default.xml
├── faces_temp/             # Folder storing 50 images per user
├── employees_temp.xlsx     # Auto-generated Excel log
└── README.md

✅ Features
📸 Capture 50 face images per user via webcam
📁 Images stored in folders named after the user
📄 Excel log automatically created and maintained
🗄️ SQL tables for employees, faces, and attendance
🧠 LBPH-based model training (trainer_safe.yml)
📷 Live face recognition (with per-day duplicate prevention)
📊 Attendance history per user with calendar-based filter
📤 Export attendance logs to Excel
🗑️ Deletion: removes user from DB + Excel + image folder + model

▶️ Installation and Setup
✅ 1. Install Required Libraries
bash
pip install opencv-python numpy mysql-connector-python openpyxl flask tkcalendar pillow

✅ 2. MySQL Configuration
Create database and tables:
sql
-- Create database
CREATE DATABASE IF NOT EXISTS github_web_db;
USE github_web_db;

-- 2. employees table
CREATE TABLE IF NOT EXISTS employees (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    department VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    photo_path TEXT
);

-- 3. attendance table
CREATE TABLE IF NOT EXISTS attendance (
    id INT AUTO_INCREMENT PRIMARY KEY,
    employee_id INT NOT NULL,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status ENUM('IN', 'OUT') DEFAULT 'IN',
    FOREIGN KEY (employee_id) REFERENCES employees(id) ON DELETE CASCADE
);

-- 4. faces table
CREATE TABLE IF NOT EXISTS faces (
    id INT AUTO_INCREMENT PRIMARY KEY,
    employee_id INT NOT NULL,
    encoding LONGTEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (employee_id) REFERENCES employees(id) ON DELETE CASCADE
);

▶️ Run the App
Option A — 🖥️ Tkinter GUI:
C:\Users\"your_user_name"> cd C:\Users\"your_username"\Documents\GitHub\face-recognition-attendance
python tkinter.py

Option B — 🌐 Flask Web Interface:
C:\Users\"your_user_name"> cd C:\Users\"your_username"\Documents\GitHub\face-recognition-attendance
python app.py
# Then open http://127.0.0.1:5000 in browser

💼 Workflow Summary
Add User
recognition.py runs and captures 50 face images

Creates folder faces_temp/<name>/
Logs paths to employees_temp.xlsx

Save System
Runs save_sql.py → stores Excel data to MySQL
Runs train.py → model trained with current DB photos

Start Recognition
recognitionStep2.py runs and logs attendance live

Delete User
From GUI/Web: Deletes from SQL, Excel, face folder
Runs train.py to update model automatically

Export Attendance
Generates full Excel export of all attendance data

🔥 Flask Notes
app.py uses subprocess.Popen() to run scripts safely.
Trainer model updates immediately after user deletion.
All paths and database configs are centralized in common_paths.py and db_utils.py.
Excel and image folders are always in sync.

⚠️ Important Tips
❌ Avoid Turkish/special characters: Use Oguz, not Oğuz
❌ No spaces in names: Use ali_kaya instead of Ali Kaya
✅ Webcam must be accessible
✅ Excel and image folders are regenerated for consistency

🛠️ Known Issues & Fixes
| Issue                    | Fix                                      |
| ------------------------ | ---------------------------------------- |
| `tkcalendar` not found   | `pip install tkcalendar`                 |
| `openpyxl` error         | `pip install openpyxl`                   |
| MySQL connection refused | Check credentials / restart MySQL server |
| Flask auto-reload issues | Flask `debug=False`, use `Popen()`       |

👨‍💻 Developer
👤 Oğuz Aladağ
🎓 Information Systems Engineering
📫 oguz_aladag06@hotmail.com
🌐 GitHub: @ogithup














