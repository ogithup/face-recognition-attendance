# 👤 Face Recognition Attendance System (Python + OpenCV + MySQL)

A complete facial recognition-based attendance system using Python, OpenCV, MySQL, and Flask. It enables you to register users via webcam, train a model, recognize faces in real time, and record attendance data. A simple web interface allows you to manage users and monitor attendance.

---

## 🔄 Updates (June 30, 2025)

- ✅ Flask web panel now includes **Delete User 🗑️** functionality
- ✅ Deleting a user also removes:
  - The user's SQL records (`employees` and `attendance` tables)
  - Their image folder in the `faces_temp/` directory
- ✅ JavaScript effects added:
  - Button click animations (`.clicked` class)
  - Confirmation dialog before deleting a user
- ✅ Cleaner UI with hover, transition, and responsive styling
- ✅ Only real users (not total images) are shown as **user count**
- ✅ Switched from **Temp folder** to a **persistent directory**:  
  `C:\Users\<username>\AppData\Local\FaceRecognitionApp`

---

## 📌 File Storage (No Temp Usage)

All face images and related data are now stored in a persistent local folder:

📂 **Main directory**:  
`C:\Users\<username>\AppData\Local\FaceRecognitionApp`

📁 Contents:
- `faces_temp/` → face image folders per user
- `employees_temp.xlsx` → Excel log of names and paths
- `trainer_safe.yml` → trained LBPH face recognition model
- `haarcascade_safe.xml` → Haarcascade classifier
- `labels_map.txt` → ID-to-path map for trained model

✔️ These files are preserved across reboots and not deleted like temp files.

---

## 🇬🇧 What Happens in `app.py`?

### 🔧 Configuration
- Persistent storage paths (`common_paths.py`)
- Haarcascade safety check
- MySQL credentials

### 🏠 `/` Route – Home
- Displays today’s attendance and registered user list

### ➕ `/add_person`
- Starts webcam via `recognition.py`, collects 50 face images
- Saves images into user folder
- Creates an Excel file with image paths

### 💾 `/save_to_sql`
- Reads the Excel file
- Inserts users into MySQL `employees` table
- Runs `train.py` to train the model and save `trainer.yml`

### 🟢 `/start_recognition`
- Calls `recognitionStep2.py` to start face recognition
- Matches faces and logs attendance into `attendance` table

### 🗑️ `/delete_user`
- Deletes:
  - User from `employees` and `attendance` tables
  - Their folder in `faces_temp/`
- A confirmation popup ensures safety before deletion

---

## 🇹🇷 `app.py` Ne Yapar?

### 🔧 Yapılandırma
- Kalıcı dizinler `common_paths.py` ile belirlenir
- Haarcascade ve veritabanı ayarları kontrol edilir

### 🏠 Ana Sayfa (`/`)
- Günlük yoklamaları ve kullanıcı listesini gösterir

### ➕ `/add_person`
- Kamera açılır, 50 yüz fotoğrafı alınır
- Kullanıcıya özel klasör ve Excel dosyası oluşturulur

### 💾 `/save_to_sql`
- Excel'deki kullanıcılar MySQL veritabanına eklenir
- `train.py` çalıştırılarak model eğitilir ve kaydedilir

### 🟢 `/start_recognition`
- Canlı kamera tanıma başlatılır (`recognitionStep2.py`)
- Tanınan kişi için günlük giriş kaydı eklenir

### 🗑️ `/delete_user`
- Kullanıcıyı SQL’den ve dosya sisteminden siler
- Silmeden önce onay penceresi çıkar

---

## 🧩 Özellikler / Features

- ✅ Webcam face data collection (50 photos)
- ✅ Excel-based data registration
- ✅ MySQL database integration (insert + log attendance)
- ✅ LBPH model training
- ✅ Real-time face recognition
- ✅ Flask-based responsive UI
- ✅ User deletion with JS confirmation
- ✅ Animations and effects (click, hover, transition)

---

## 🧰 Technologies Used

- Python
- OpenCV (LBPH + Haarcascade)
- Flask
- MySQL
- Openpyxl
- HTML + CSS + JavaScript (confirm, animations)

---

## 📁 File Structure

```plaintext
face-recognition-attendance/
├── app.py                     # Main Flask app
├── train.py                   # Train model using images
├── recognition.py             # Capture face images
├── recognitionStep2.py        # Real-time recognition
├── save_sql.py                # Save Excel to MySQL
├── excel_to_sql.py            # (Optional) Convert all images to Excel
├── common_paths.py            # Centralized path definitions
├── schema.sql                 # MySQL table schema
├── templates/
│   └── index.html             # Web interface
├── static/
│   ├── style.css              # UI styling
│   └── script.js              # JS animations + confirm dialogs
├── requirements.txt           # Python dependencies
└── README.md                  # Project overview and usage
