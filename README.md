# 👤 Face Recognition Attendance System (Python + OpenCV + MySQL)

This project is a facial recognition-based attendance system for tracking employee check-ins and check-outs. User face images are processed using OpenCV, stored in a MySQL database, and managed through a Flask-based web interface. Employee data can also be bulk uploaded via Excel files.

---

## 📌 Important Note – Local Temp Folder

- During face data collection and model training, temporary files are saved in your system's local **Temp folder**.
- These include:
  - `employees_temp.xlsx` → stores names and face image paths
  - `faces_temp/` → stores face images for each user
  - `trainer_safe.yml` → trained face recognition model
- **To view these files:**
  - Press `Win + R`
  - Type `%temp%` and press Enter
  - Navigate to the `faces_temp` and related files

---

## 🇬🇧 What Happens in `app.py`?

`app.py` is the main controller for the entire Flask application. Here’s what it does step-by-step:

### 1. Configuration
- Defines project root and temp paths: `faces_temp`, `employees_temp.xlsx`, etc.
- Connects to MySQL database via `DB_CONFIG`

### 2. `/` Route – Home Page
- Displays today's attendance (only for the current day)
- Shows list of employees
- Uses HTML `index.html` template to render data

### 3. `/add_person` – Add New Employee
- Takes a name from the form input
- Calls `recognition.py` to collect 50 face images via webcam
- Stores images in `faces_temp/<name>/`
- Creates `employees_temp.xlsx` with name + image paths

### 4. `/save_to_sql` – Save to MySQL and Train Model
- Reads the `employees_temp.xlsx` file
- Inserts employee and photo path into `employees` table
- Calls `train.py` to train an LBPH face recognition model using those photos

### 5. `/start_recognition` – Start Real-time Attendance
- Calls `recognitionStep2.py`
- Opens webcam, identifies faces, and logs attendance if a match is found
- Writes entry to `attendance` table in database

---

## 🇹🇷 `app.py` Ne Yapar?

`app.py` Flask tabanlı arayüzün merkez dosyasıdır. Görevleri adım adım:

### 1. Yapılandırma
- `faces_temp`, `employees_temp.xlsx` gibi geçici yolları tanımlar
- MySQL veritabanı bağlantı ayarlarını yapar

### 2. `/` Ana Sayfa
- Bugüne ait yoklamayı listeler
- Kayıtlı çalışanları listeler
- `index.html` şablonunu kullanarak sayfayı oluşturur

### 3. `/add_person` – Yeni Kişi Ekle
- Formdan alınan ismi alır
- `recognition.py` dosyasını çağırarak kamera ile 50 yüz fotoğrafı toplar
- `faces_temp/<isim>/` klasörüne kaydeder
- Foto yollarıyla birlikte `employees_temp.xlsx` dosyasını oluşturur

### 4. `/save_to_sql` – SQL'e Kaydet & Model Eğit
- Excel dosyasını okur
- Her satırdaki ismi ve foto yolunu `employees` tablosuna yazar
- `train.py` dosyasını çalıştırarak LBPH yüz tanıma modelini eğitir

### 5. `/start_recognition` – Canlı Tanıma Başlat
- `recognitionStep2.py` dosyasını çalıştırır
- Kamera açılır, yüz tanınırsa giriş veritabanına yazılır
- `attendance` tablosuna kayıt oluşturur

---

## Özellikler / Features

- ✅ 50 fotoğrafla yüz verisi toplama (otomatik yönlendirme ile)
- ✅ `employees.xlsx` ile toplu çalışan yükleme
- ✅ MySQL'e çalışan ve yüz verisi kaydı
- ✅ `train.py` ile LBPH modeli eğitme
- ✅ `recognition.py` ile canlı kamera ile yüz tanıma ve MySQL'e yoklama kaydı
- ✅ Flask tabanlı web arayüzü: kişi ekleme, listeleme, kontrol
- ✅ Gerçek zamanlı güncellenebilir yapı

---

## 🧰 Kullanılan Teknolojiler / Technologies

- Python
- OpenCV (Haarcascade + LBPH)
- MySQL / MySQL Connector
- Flask
- Openpyxl
- PIL / NumPy

---

## 📁 Klasör ve Dosya Yapısı / File Structure

```plaintext
face-recognition-attendance/
├── app.py                     # Flask web arayüzü / main app controller
├── train.py                   # Model eğitimi / model training
├── recognition.py             # Yüz fotoğrafı toplama / face capture
├── recognitionStep2.py        # Canlı tanıma / real-time recognition
├── save_sql.py                # SQL'e veri yazma / saving to MySQL
├── excel_to_sql.py            # Excel'den verileri al / import from Excel
├── schema.sql                 # MySQL tablo yapısı / database schema
├── requirements.txt           # Gerekli paketler / dependencies
├── templates/
│   └── index.html             # Web arayüz HTML
├── static/                    # CSS, JS gibi statik dosyalar
├── .gitignore                 # Hariç tutulan dosyalar listesi
├── README.md                  # Bu belge
```
