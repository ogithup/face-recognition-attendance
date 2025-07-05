# 👤 Face Recognition Attendance System (Python + OpenCV + MySQL)

A complete facial recognition-based attendance system using **Python**, **OpenCV**, **MySQL**, and **Tkinter**. Users can be registered via webcam, trained with an LBPH model, and recognized in real time. A GUI built with Tkinter offers full control and visual feedback.

---

## 🔄 Recent Updates (July 5, 2025)

* ✅ Tkinter-based stable GUI (replaced Flask due to async errors)
* ✅ Live face recognition with attendance logging
* ✅ Prevents multiple entries for the same person in one day
* ✅ Excel-based user image log
* ✅ LBPH model training and image classification
* ✅ Separate `db_utils.py` for SQL logic
* ✅ Centralized paths via `common_paths.py`
* ✅ Attendance history with calendar date filtering
* ✅ Export attendance to Excel
* ✅ User deletion with full cleanup (DB + photo folder)

---

## 📁 File Structure

```plaintext
face-recognition-attendance/
├── tkinterr.py                 # Main GUI (Tkinter)
├── recognition.py         # Webcam photo capture
├── recognitionStep2.py    # Real-time face recognition & SQL logging
├── train.py               # Train LBPH model using images
├── save_sql.py            # Save Excel data to MySQL
├── excel.py               # Create Excel from image folders
├── common_paths.py        # Persistent path definitions
├── db_utils.py            # Check for existing users in DB
├── haarcascade_frontalface_default.xml
├── faces/                 # Saved face images by person
├── employees.xlsx         # Image log for Excel import
└── README.md              # Project overview and usage guide
```

---

## ✅ Features

* 📸 Capture 50 face images per user via webcam
* 📁 Store each user's images in a dedicated folder
* 📊 Create an Excel file for every user added
* 🗄️ Insert users into MySQL (`employees` table)
* 🧐 Train a face recognition model (LBPH)
* 🟢 Live face recognition and attendance logging
* 🔄 Prevents duplicate entries per day
* 📋 View real-time attendance grouped per user
* 📅 Calendar-based filter for attendance per user
* 📤 Export all attendance logs to Excel
* 🗑️ Delete users (DB + image folder) from GUI

---

## ▶️ How to Run the Tkinter-Based Attendance System

This project is a **Tkinter-based facial recognition attendance system**. It requires Python, OpenCV, MySQL, and other dependencies to run smoothly.

### ✅ 1. Install Required Libraries

```bash
pip install opencv-python numpy mysql-connector-python openpyxl flask tkcalendar
```

### ✅ 2. MySQL Configuration

Create a database in MySQL:

```sql
CREATE DATABASE github_web_db;
```

Then create the required tables:

```sql
USE github_web_db;

CREATE TABLE employees (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255) NOT NULL
);

CREATE TABLE faces (
    id INT AUTO_INCREMENT PRIMARY KEY,
    employee_id INT,
    image_path TEXT,
    FOREIGN KEY (employee_id) REFERENCES employees(id)
);

CREATE TABLE attendance (
    id INT AUTO_INCREMENT PRIMARY KEY,
    employee_id INT,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (employee_id) REFERENCES employees(id)
);
```

Update your `DB_CONFIG` in `app.py` accordingly.

### ✅ 3. Project Structure

```
face-recognition-attendance/
├── tkinterr.py          # Main GUI (Tkinter)
├── recognition.py       # Capture face images
├── excel.py             # Export image paths to Excel
├── save_sql.py          # Save user data to SQL
├── train.py             # Train LBPH face recognizer
├── recognitionStep2.py  # Real-time face recognition and logging
├── db_utils.py          # Reusable DB functions
├── common_paths.py      # Centralized paths
├── haarcascade_frontalface_default.xml
└── faces/               # Folder storing face images per user
```

### ✅ 4. Run the App

#### ▶️ Option A: From Terminal

```bash
cd path/to/your/project
python tkinterr.py
```

#### ▶️ Option B: From VS Code

- Open the folder in **VS Code**
- Right-click on `app.py` → `Run Python File in Terminal`

### 💡 Example Workflow

1. Enter name and click “Add New Person”
2. System captures 50 images → saves to `/faces/<name>/`
3. Click “Save System” → writes to MySQL + trains model
4. Click “Start Recognition” → opens live cam, logs attendance
5. Use “History” to see log per user
6. Use “📅 Filter by Date” to search specific dates
7. Export to Excel via “📤 Export Attendance to Excel”

---

### 📌 Notes

- **Do not use Turkish characters (ç, ğ, ü, ş, ı)** in names or folders — use only ASCII (e.g., `Oguz`, `Gunel`).
-**Do not use space blank use user_name** like this.
- You must have a **working webcam**.
- Face images are stored under:
```
C:\FaceRecognitionApp\faces_temp
```


---
### 🆘 Troubleshooting

- `No module named 'tkcalendar'` → Run: `pip install tkcalendar`
- `ModuleNotFoundError: openpyxl` → Run: `pip install openpyxl`
- `Can't connect to MySQL` → Check DB credentials and ensure MySQL, MySQL Wrokbench is running.

---


**Needs Fixes***
- 🔧 **Flask Crash Issue**: The older version using `app.py` with Flask had stability issues on some systems, especially with thread handling or browser refresh. This GUI version uses `Tkinter` for improved reliability. The Flask version may still be used for web-based systems, but further improvements are required in that version of `app.py`.

