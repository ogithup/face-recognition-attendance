import cv2
import numpy as np
import mysql.connector
from datetime import datetime
import os
import shutil
import tempfile

# Geçici dosya yolları (Option 1)
MODEL_PATH = os.path.join(tempfile.gettempdir(), "trainer_safe.yml")
HAAR_ORIGINAL_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "haarcascade_frontalface_default.xml")
HAAR_PATH = os.path.join(tempfile.gettempdir(), "haarcascade_safe.xml")

# Geçici klasöre trainer.yml yazıldı mı kontrol et
if not os.path.exists(MODEL_PATH):
    print(f"❌ trainer.yml bulunamadı!\nBeklenen geçici yol: {MODEL_PATH}\nLütfen önce train.py dosyasını çalıştırarak modeli eğitin.")
    exit()

# Haarcascade kopyalanmazsa Türkçe karakter sorunu çıkar
if not os.path.exists(HAAR_ORIGINAL_PATH):
    print(f"❌ Haarcascade XML bulunamadı!\nBeklenen yol: {HAAR_ORIGINAL_PATH}")
    exit()

shutil.copyfile(HAAR_ORIGINAL_PATH, HAAR_PATH)

# Model ve Haarcascade yükle
face_cascade = cv2.CascadeClassifier(HAAR_PATH)
if face_cascade.empty():
    print(f"❌ Haarcascade yüklenemedi! Geçici yol: {HAAR_PATH}")
    exit()

recognizer = cv2.face.LBPHFaceRecognizer_create()
recognizer.read(MODEL_PATH)
print(f"✅ Model yüklendi: {MODEL_PATH}")

# Veritabanı bağlantısı
conn = mysql.connector.connect(
    host="localhost",
    user="root_user",
    password="Root1234!",
    database="github_web_db"
)
cursor = conn.cursor()
cursor.execute("SELECT id, name FROM employees")
people = dict(cursor.fetchall())
conn.close()

# Kamera başlat
cap = cv2.VideoCapture(0)
if not cap.isOpened():
    print("❌ Kamera açılamadı!")
    exit()

kayitli_ids = set()
print("🔍 Yüz tanıma başlatıldı. ESC ile çık.")

while True:
    ret, frame = cap.read()
    if not ret:
        continue

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = face_cascade.detectMultiScale(gray, 1.3, 5)

    for (x, y, w, h) in faces:
        face = gray[y:y+h, x:x+w]
        face = cv2.resize(face, (200, 200))

        label, confidence = recognizer.predict(face)
        name = people.get(label, "Bilinmeyen")

        if confidence < 55:
            color = (0, 255, 0)
            text = f"{name} ({confidence:.0f})"

            if label not in kayitli_ids:
                conn = mysql.connector.connect(
                    host="localhost",
                    user="root_user",
                    password="Root1234!",
                    database="github_web_db"
                )
                cursor = conn.cursor()
                cursor.execute(
                    "SELECT * FROM attendance WHERE employee_id=%s AND DATE(timestamp)=CURDATE()", (label,)
                )
                if cursor.fetchone() is None:
                    cursor.execute("INSERT INTO attendance (employee_id) VALUES (%s)", (label,))
                    conn.commit()
                    print(f"✅ Giriş kaydedildi: {name}")
                conn.close()
                kayitli_ids.add(label)
        else:
            text = "Bilinmeyen"
            color = (0, 0, 255)

        cv2.putText(frame, text, (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.9, color, 2)
        cv2.rectangle(frame, (x, y), (x+w, y+h), color, 2)

    cv2.imshow("Yüz Tanıma", frame)
    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()
