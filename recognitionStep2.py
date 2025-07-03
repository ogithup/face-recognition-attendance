import cv2
import numpy as np
import mysql.connector
from datetime import datetime, timedelta
import os
import shutil
import time
from common_paths import HAAR_ORIGINAL_PATH, HAAR_SAFE_PATH, TRAINER_PATH

# Model dosyası kontrolü
if not os.path.exists(TRAINER_PATH):
    print(f"❌ Model dosyası bulunamadı: {TRAINER_PATH}")
    print("📌 Lütfen önce train.py dosyasını çalıştırarak modeli eğitin.")
    exit()

# Haarcascade geçici dizine kopyalanmazsa sorun çıkar
if not os.path.exists(HAAR_SAFE_PATH):
    shutil.copyfile(HAAR_ORIGINAL_PATH, HAAR_SAFE_PATH)

# Haarcascade ve modeli yükle
face_cascade = cv2.CascadeClassifier(HAAR_SAFE_PATH)
if face_cascade.empty():
    print(f"❌ Haarcascade yüklenemedi! Yol: {HAAR_SAFE_PATH}")
    exit()

recognizer = cv2.face.LBPHFaceRecognizer_create()
recognizer.read(TRAINER_PATH)
print(f"✅ Model yüklendi: {TRAINER_PATH}")

# Veritabanı bağlantısı
try:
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
except Exception as e:
    print(f"❌ Veritabanı hatası: {e}")
    exit()

# Kamera başlat
cap = cv2.VideoCapture(0)
if not cap.isOpened():
    print("❌ Kamera açılamadı!")
    exit()

print("🔍 Yüz tanıma başlatıldı. ESC ile çık.")
kayitli_ids = {}

while True:
    ret, frame = cap.read()
    if not ret:
        continue

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = face_cascade.detectMultiScale(gray, 1.3, 5)

    for (x, y, w, h) in faces:
        face = cv2.resize(gray[y:y+h, x:x+w], (200, 200))
        label, confidence = recognizer.predict(face)
        name = people.get(label, "Bilinmeyen")

        if confidence < 55:
            color = (0, 255, 0)
            text = f"{name} ({confidence:.0f})"

            now = datetime.now()
            last_time = kayitli_ids.get(label)

            # Her kullanıcı için sadece bugün içinde ilk giriş alınsın
            if not last_time:
                try:
                    conn = mysql.connector.connect(
                        host="localhost",
                        user="root_user",
                        password="Root1234!",
                        database="github_web_db"
                    )
                    cursor = conn.cursor()
                    cursor.execute("""
                        SELECT * FROM attendance 
                        WHERE employee_id = %s AND DATE(timestamp) = CURDATE()
                    """, (label,))

                    if cursor.fetchone() is None:
                        cursor.execute("INSERT INTO attendance (employee_id) VALUES (%s)", (label,))
                        conn.commit()
                        print(f"✅ Giriş kaydedildi: {name}")
                        kayitli_ids[label] = now
                    conn.close()
                except Exception as e:
                    print(f"❌ Kayıt hatası: {e}")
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
