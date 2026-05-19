# Face Recognition Attendance with Emotion Analysis

Python tabanli bu proje, webcam ile yuz kaydi alir, LBPH modeli ile kisi tanir, attendance kaydeder ve canli akista duygu etiketi ile skorunu gosterir.

## Guncel yapi

```text
face-recognition-attendance/
|-- app.py
|-- tkinterr.py
|-- recognition.py
|-- recognitionStep2.py
|-- save_sql.py
|-- train.py
|-- face_attendance/
|   |-- config.py
|   |-- database.py
|   `-- services/
|       |-- capture.py
|       |-- emotion.py
|       |-- live_recognition.py
|       |-- sql_sync.py
|       `-- trainer.py
|-- templates/
|   `-- index.html
|-- schema.sql
|-- requirements.txt
`-- storage/
```

## Ozellikler

- Webcam ile kisi basi 50 yuz gorseli toplar.
- Excel kaydini SQL veritabanina senkronize eder.
- `opencv-contrib-python` ile LBPH model egitimi yapar.
- Canli tanimada kisiyi bulur, attendance yazar, duygu etiketi ve skorunu gosterir.
- Attendance tablosuna `emotion_label` ve `emotion_score` alanlarini kaydeder.
- Flask ve Tkinter arayuzleri ayni servis katmanini kullanir.

## Kurulum

```bash
pip install -r requirements.txt
```

Gerekli temel paketler:

- `opencv-contrib-python`
- `flask`
- `mysql-connector-python`
- `openpyxl`
- `pillow`
- `tkcalendar`
- `fer`

## Veritabani

Varsayilan veritabani ayarlari:

- Host: `localhost`
- User: `root`
- Password: ``
- Database: `github_web_db`

Isterseniz ortam degiskenleri ile degistirebilirsiniz:

- `FACE_APP_DB_HOST`
- `FACE_APP_DB_USER`
- `FACE_APP_DB_PASSWORD`
- `FACE_APP_DB_NAME`

Uygulama acilisinda `schema.sql` otomatik uygulanir. Mevcut `attendance` tablosunda eksikse `emotion_label` ve `emotion_score` kolonlari da eklenir.

## Calistirma

Flask paneli:

```bash
python app.py
```

Tkinter masaustu arayuzu:

```bash
python tkinterr.py
```

Canli tanima:

```bash
python recognitionStep2.py
```

## Notlar

- `cv2.face` kullanimindan dolayi `opencv-python` yerine `opencv-contrib-python` gerekir.
- `fer` kutuphanesi kurulu degilse sistem yuz tanimaya devam eder, sadece duygu etiketi uretilmez.
- Uretilen gecici veriler repo icindeki `storage/` klasorune yazilir.
