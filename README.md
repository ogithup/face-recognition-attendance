# 👤 Face Recognition Attendance System (Python + OpenCV + MySQL)

A complete facial recognition-based attendance system using **Python**, **OpenCV**, **MySQL**, and **Flask**. Users can be registered via webcam, trained with an LBPH model, and recognized in real time. A web interface built with Flask offers full control and visual feedback.

---

## 🔄 Recent Updates (July 3, 2025)

* ✅ Live face recognition with attendance logging
* ✅ Prevents multiple entries for the same person in one day
* ✅ Flask-based modern and responsive UI
* ✅ Flash messages for feedback (success, warning, error)
* ✅ Excel-based user import and image log
* ✅ LBPH model training and image classification
* ✅ Separate `db_utils.py` for SQL logic
* ✅ Centralized paths via `common_paths.py`
* ✅ “Show Details” expands user's multiple entries
* ✅ "Refresh" button for real-time updates
* ⚠️ **Note**: Non-ASCII characters (e.g., `ğ`, `ü`, `ş`) are not supported in file/folder names. Use ASCII names like `Oguz`, `Cagla`, `Gunel`.

---

## 📁 File Structure

```plaintext
face-recognition-attendance/
├── app.py                 # Main Flask app with all routes
├── recognition.py         # Webcam photo capture
├── recognitionStep2.py    # Real-time face recognition & SQL logging
├── train.py               # Train LBPH model using images
├── save_sql.py            # Save Excel data to MySQL
├── excel.py               # Create Excel from image folders
├── common_paths.py        # Persistent path definitions
├── db_utils.py            # Check for existing users in DB
├── templates/
│   └── index.html         # Main web interface (Flask Jinja2)
├── static/
│   └── script.js          # JavaScript UI helpers
├── faces/                 # Saved face images by person
├── employees.xlsx         # Image log for Excel import
├── trainer.yml            # Trained LBPH model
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
* 🗑️ Delete users (DB + image folder) from web panel
* 🪄 Visual feedback and animations via JavaScript and Flash

---

## 🧠 Intelligent Attendance Logging

* 🔐 **Each person can only log attendance once per day**
* 🕒 If the same face is continuously shown, no duplicate entry is made
* 📌 Efficient SQL check and caching via Python logic
* ✅ Keeps data clean and prevents spamming

---

## 💻 Web Interface Highlights

* 👥 **Total User Count**
* 📅 **Today's Attendance** (grouped per user)
* ➕ **User Add Panel** (input name, start camera)
* 📚 **Save to SQL + Train** button
* 🗑️ **Delete User** with confirmation
* 📟 Flash messages (green/yellow/red for success/warning/error)
* 🔄 **Refresh Button** to update without page reload
* 👟 Expand user rows to see timestamped entries

---

## ⚙️ Setup Instructions

1. ✅ Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

2. ✅ Configure MySQL and create the database:

   ```sql
   CREATE DATABASE github_web_db;
   ```

3. ✅ Update `DB_CONFIG` in `app.py` and `db_utils.py`.

4. ✅ Launch Flask server:

   ```bash
   python app.py
   ```

5. 🔧 Start using the web interface:

   * Add new users
   * Save and train model
   * Start recognition
   * View attendance
   * Delete users

---

## ⚠️ Limitations

* ❌ **No Turkish characters in folder names**
  Use `Oguz` instead of `Oğuz`, `Gunel` instead of `Günel`, etc.

* 📸 Requires a working webcam and OpenCV support

* 📀 All face data is stored in:

  ```
  C:\Users\<username>\AppData\Local\FaceRecognitionApp
  ```
