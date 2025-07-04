👤 Face Recognition Attendance System (Python + OpenCV + MySQL + Tkinter)
A complete facial recognition-based attendance system using Python, OpenCV, MySQL, and Tkinter. Users are registered via webcam, trained using the LBPH algorithm, and recognized in real time. This version offers a robust Tkinter-based desktop interface, replacing the previously unstable Flask-based web UI.

🔄 Recent Updates (July 5 ,2025)
✅ Real-time face recognition with attendance logging

✅ Tkinter GUI: no browser required

✅ Live user list with delete and attendance history

✅ Auto-refresh every 5 seconds

✅ Single-click: Capture face + Save to Excel

✅ MySQL-based user and attendance database

✅ LBPH training from webcam images

✅ Face image logging and Excel export

✅ Unicode-safe image pathing

✅ Error handling via message boxes

🔁 Fixes & Transition from Flask
🧩 Why Tkinter Instead of Flask?
Previously, this system used a Flask-based web interface, but frequent issues emerged:

❌ Flask server randomly crashed when used in multiple browser tabs

❌ Threading and subprocess conflicts (e.g., launching OpenCV or model training) caused instability

❌ Static files (index.html, script.js) were sometimes cached, leading to outdated UIs

❌ Flash messages were unreliable on certain systems

❌ Not portable across systems without configuring browsers, ports, etc.

✅ Tkinter Advantages
No browser or server required – runs as a standalone desktop GUI

All face-related actions (capture, train, recognize) are bound to buttons

SQL and file system operations are centralized

GUI automatically refreshes every 5 seconds

More stable and portable, especially on Windows environments

📁 Project Structure
face-recognition-attendance/
├── tkinterr.py                 # Tkinter GUI interface
├── recognition.py         # Capture face images via webcam
├── recognitionStep2.py    # Real-time recognition + attendance logging
├── train.py               # LBPH model training
├── save_sql.py            # Import from Excel to SQL
├── excel.py               # Export face folders to Excel
├── db_utils.py            # Check duplicates in DB
├── common_paths.py        # Persistent folder/file paths
├── faces_temp/            # Saved face images per person
├── employees_temp.xlsx    # Face image Excel log
├── trainer_safe.yml       # Trained LBPH model
├── labels_map.txt         # Label-ID mapping
✅ Features
📸 Capture 50 face images per user

📁 Store images in faces_temp/<username>/

📊 Log image paths in Excel (employees_temp.xlsx)

🗃️ Import Excel data into MySQL (employees table)

🧠 Train LBPH model from captured faces

🔍 Real-time recognition and attendance registration

🛡️ Prevent duplicate attendance per user per day

📋 View user list and their attendance history

🗑️ Delete all data related to a user with one click

🔁 GUI auto-refresh for real-time updates

⚙️ Setup Instructions
✅ Install required Python packages:
pip install -r requirements.txt

✅ Create MySQL database:
CREATE DATABASE github_web_db;
✅ Update DB_CONFIG in app.py and db_utils.py to match your MySQL credentials.

✅ Launch the application:

python tkinterr.py
🎯 Inside the app:

Add new users with face capture

Save and train the model

Start real-time recognition

View and delete users and logs

💡 Smart Attendance Logging
✔️ Each person can only log once per day

✔️ Prevents multiple entries even if the face stays in view

✔️ SQL lookup prevents duplication

✔️ Face folder and Excel remain in sync

❗ Notes & Limitations
⚠️ Avoid Turkish special characters in folder or file names (e.g., ğ, ü, ş)
➤ Use ASCII-only names like Oguz, Gunel, Cagla

📸 Requires an accessible webcam and OpenCV-compatible environment
