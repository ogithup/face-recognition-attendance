# 👤 Face Recognition Attendance System (Python + OpenCV + MySQL)

A complete facial recognition-based attendance system using Python, OpenCV, MySQL, and Flask. This system allows users to be registered via webcam, trained using an LBPH model, and recognized in real time. A web interface built with Flask helps manage all operations with visual feedback.

---

## 🔄 Recent Updates (July 1, 2025)
- ✅ Web interface via Flask
- ✅ Live face detection and real-time attendance logging
- ✅ User registration via webcam
- ✅ MySQL database integration for users and attendance
- ✅ Excel-based user import and log
- ✅ Model training using LBPH
- ✅ User deletion with confirmation
- ✅ JavaScript animations and confirmation dialogs
- ✅ Flash message support on UI (success/warning/error)
- ✅ Turkish interface and messages
- ⚠️ **Note**: Non-ASCII characters (e.g. `ğ`, `ü`, `ş`) are not supported in file/folder names. Use normalized names (e.g. `Oguz` instead of `Oğuz`).

---

## 📂 File Structure

```plaintext
face-recognition-attendance/
├── app.py                 # Main Flask app
├── recognition.py         # Face image capture
├── recognitionStep2.py    # Live face recognition
├── train.py               # Model training (LBPH)
├── save_sql.py            # Insert Excel data into MySQL
├── excel.py               # Create Excel from image folders
├── common_paths.py        # File and folder paths
├── db_utils.py            # SQL helper functions (e.g., duplicate check)
├── templates/
│   └── index.html         # Main web UI (Jinja2)
├── static/
│   └── script.js          # UI animations and confirmations
├── faces/                 # All user face folders
├── employees.xlsx         # Excel log of images
├── trainer.yml            # LBPH trained model
└── README.md              # Project overview and instructions


⚙️ Technologies Used
Python
OpenCV (with Haarcascade + LBPH Face Recognizer)
Flask
MySQL (via mysql-connector-python)
HTML + JavaScript
Openpyxl (Excel integration)

✅ Features
Add a new person by capturing 50 face images
Store faces in uniquely named folders
Automatically log image paths to Excel
Insert Excel records into MySQL (employees table)
Train a facial recognition model
Recognize people live and log attendance
View today's attendance list
Delete users from SQL + file system
UI flash messages for feedback (success, warning, error)

🖼️ User Interface
The web interface (via index.html) shows:
👥 Total registered users
📅 Today's attendance list (live)
➕ User registration form
📚 "Save to SQL and Train" button
🗑️ Delete user button with confirmation
⚠️ Flash alerts for operations (in Turkish)

🔧 How to Use
pip install -r requirements.txt
Ensure MySQL is running and database is created
Update DB_CONFIG in app.py and db_utils.py
Start the web server:
python app.py

Use the interface to:
Add user
Train model
Start recognition
Delete user


⚠️ Known Limitations
❌ Turkish characters (ğ, ü, ş, ç, ö, ı) in folder names may cause issues on some systems. Use ASCII-only names like Oguz, Cagla, Gunel.



