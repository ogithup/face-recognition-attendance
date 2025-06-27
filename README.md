# 👤 Face Recognition Attendance System (Python + OpenCV + MySQL)

Bu proje, çalışanların yüz tanıma yoluyla giriş-çıkışlarını takip eden bir yoklama sistemidir. Kullanıcıların yüz fotoğrafları OpenCV ile işlenir, MySQL veritabanına kaydedilir, ve Flask tabanlı bir web arayüzü üzerinden yönetilir. Çalışan verileri Excel dosyasıyla toplu olarak sisteme yüklenebilir.

---

##  Özellikler

- ✅ 50 fotoğrafla yüz verisi toplama (otomatik yönlendirme ile)
- ✅ `employees.xlsx` ile toplu çalışan yükleme
- ✅ MySQL'e çalışan ve yüz verisi kaydı
- ✅ `train.py` ile LBPH modeli eğitme
- ✅ `recognition.py` ile canlı kamera ile yüz tanıma ve MySQL'e yoklama kaydı
- ✅ Flask tabanlı web arayüzü: kişi ekleme, listeleme, kontrol
- ✅ Gerçek zamanlı güncellenebilir yapı

---

## 🧰 Kullanılan Teknolojiler

- Python
- OpenCV (Haarcascade + LBPH)
- MySQL / MySQL Connector
- Flask (web arayüz)
- Openpyxl (Excel'den veri çekmek için)
- PIL / NumPy (görüntü işlemleri)

---

## 📁 Klasör ve Dosya Yapısı

```plaintext
face-recognition-attendance/
├── app.py                     # Flask web arayüzü
├── train.py                   # Yüz tanıma modeli eğitimi
├── recognition.py             # Canlı kamera ile yüz tanıma
├── recognitionStep2.py        # Alternatif gelişmiş tanıma
├── save_sql.py                # Yüz verilerini SQL'e kaydetme
├── excel_to_sql.py            # Excel'den çalışanları okuma
├── schema.sql                 # Veritabanı tablo yapısı (MySQL)
├── requirements.txt           # Gerekli Python paketleri
├── README.md                  # Proje açıklaması (bu dosya)
├── templates/                 # Flask HTML sayfaları
│   └── index.html
├── static/                    # CSS, JS gibi statik dosyalar
├── .gitignore                 # Hariç tutulan dosyalar listesi
