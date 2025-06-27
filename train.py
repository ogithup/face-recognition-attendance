import cv2
import numpy as np
import os
from PIL import Image
import mysql.connector
import json

# Haarcascade yükle
haar_path = r"C:\Users\OUZ~1\Desktop\project3\haarcascade_frontalface_default.xml"
face_cascade = cv2.CascadeClassifier(haar_path)

if face_cascade.empty():
    print(f"❌ Haarcascade yüklenemedi! Yol: {haar_path}")
    exit()

# Veritabanı bağlantısı
try:
    conn = mysql.connector.connect(
        host="localhost",
        user="root_user",
        password="Root1234!",
        database="face_web_db"  # Veritabanı adını güncelledim
    )
    cursor = conn.cursor()
    cursor.execute("SELECT id, photo_path FROM employees")
    records = cursor.fetchall()
except Exception as e:
    print(f"❌ Veritabanı bağlantı hatası: {e}")
    exit()

# Eğitim verilerini hazırlama
faces, ids = [], []

# Encoding'leri temizle
cursor.execute("DELETE FROM faces")

for emp_id, photo_path in records:
    path = photo_path.strip()
    if not os.path.exists(path):
        print(f"📂 Dosya bulunamadı: {path}")
        continue

    try:
        img = Image.open(path).convert("L")
        img_np = np.array(img, "uint8")
        detected_faces = face_cascade.detectMultiScale(img_np, scaleFactor=1.1, minNeighbors=5)

        if not detected_faces.any():
            print(f"⛔️ Yüz bulunamadı: {path}")
            continue

        for (x, y, w, h) in detected_faces:
            face = cv2.resize(img_np[y:y+h, x:x+w], (200, 200))
            faces.append(face)
            ids.append(emp_id)
            print(f"✅ Yüz işlendi: {path}")

            encoding_json = json.dumps(face.flatten().tolist())
            cursor.execute(
                "INSERT INTO faces (employee_id, encoding) VALUES (%s, %s)",
                (emp_id, encoding_json)
            )

    except Exception as e:
        print(f"❌ İşleme hatası ({path}): {e}")

# Eğitim işlemi
if not faces:
    print("⚠️ Hiç geçerli yüz bulunamadı. Eğitim yapılamadı.")
    conn.commit()
    conn.close()
    exit()

recognizer = cv2.face.LBPHFaceRecognizer_create()
recognizer.train(faces, np.array(ids))
recognizer.save(r"C:\Users\OUZ~1\Desktop\project3\trainer.yml")

conn.commit()
conn.close()

# Log dosyası
with open(r"C:\Users\OUZ~1\Desktop\project3\labels_map.txt", "w", encoding="utf-8") as f:
    for emp_id, photo_path in records:
        f.write(f"{emp_id},{photo_path}\n")

print("\n✅ Eğitim tamamlandı ve encoding'ler veritabanına kaydedildi.")
