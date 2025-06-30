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

---

## 📌 Temp Folder Usage

All face images and temporary files are stored in your system's **Temp directory**:

- `faces_temp/` → user face images
- `employees_temp.xlsx` → name/image path records
- `trainer_safe.yml` → LBPH face recognition model

🪟 To access:
- Press `Win + R`
- Type `%temp%`
- Navigate to the folders listed above

---

## 🇬🇧 What Happens in `app.py`?

### 🔧 Configuration
- Temp paths, Haarcascade model, MySQL credentials

### 🏠 `/` Route – Home
- Displays today’s attendance and registered user list

### ➕ `/add_person`
- Starts webcam via `recognition.py` and collects 50 face images
- Saves face images and Excel record

### 💾 `/save_to_sql`
- Reads Excel file and inserts users into MySQL
- Calls `train.py` to retrain model

### 🟢 `/start_recognition`
- Calls `recognitionStep2.py` to start face recognition
- Matches faces and logs attendance

### 🗑️ `/delete_user`
- Deletes a selected user from:
  - `employees` table
  - `attendance` table
  - `faces_temp/<username>/` folder
- Confirm popup shown before deletion

---

## 🇹🇷 `app.py` Ne Yapar?

### 🔧 Yapılandırma
- Geçici dosyalar, model yolu ve veritabanı ayarları tanımlanır

### 🏠 Ana Sayfa (`/`)
- Günlük yoklamaları ve kullanıcı listesini gösterir

### ➕ `/add_person`
- Kamera açılır, yüz verisi toplanır (50 fotoğraf)
- Excel dosyası oluşturulur

### 💾 `/save_to_sql`
- Excel'den MySQL'e kayıt ekler
- `train.py` ile yüz tanıma modeli eğitilir

### 🟢 `/start_recognition`
- Canlı kamera açılır, yüz tanıma yapılır
- Veritabanına katılım kaydı eklenir

### 🗑️ `/delete_user`
- Kullanıcıyı SQL'den ve dosya sisteminden siler
- Silmeden önce onay penceresi gösterilir

---

## 🧩 Özellikler / Features

- ✅ Yüz verisi toplama (50 fotoğraf)
- ✅ Excel destekli toplu veri kaydı
- ✅ SQL'e çalışan ekleme ve yoklama yazımı
- ✅ LBPH model eğitimi
- ✅ Canlı yüz tanıma ile yoklama takibi
- ✅ Flask tabanlı modern web arayüzü
- ✅ Kullanıcı silme ve doğrulama penceresi
- ✅ JavaScript animasyon ve dinamik arayüz

---

## 🧰 Kullanılan Teknolojiler / Technologies

- Python
- OpenCV (LBPH + Haarcascade)
- Flask
- MySQL
- Openpyxl
- HTML + CSS + JavaScript (click effect, confirm dialogs)

---

## 📁 Klasör Yapısı / File Structure

```plaintext
face-recognition-attendance/
├── app.py                     # Main Flask app
├── train.py                   # Model training (LBPH)
├── recognition.py             # Webcam photo capture
├── recognitionStep2.py        # Real-time face recognition
├── save_sql.py                # Save Excel data to MySQL
├── excel_to_sql.py            # Optional Excel importer
├── schema.sql                 # MySQL schema (employees + attendance)
├── templates/
│   └── index.html             # Main HTML UI
├── static/
│   ├── style.css              # CSS (optional)
│   └── script.js              # JS click effects, confirm, etc.
├── .gitignore                 # Ignored files
├── requirements.txt           # Dependencies
└── README.md                  # Project documentation
