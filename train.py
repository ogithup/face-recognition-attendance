import cv2
import numpy as np
import os
from PIL import Image
import mysql.connector
import json
import tempfile
import shutil

# Proje dizini
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
HAAR_PATH = os.path.join(BASE_DIR, "haarcascade_frontalface_default.xml")
LABELS_MAP_PATH = os.path.join(BASE_DIR, "labels_map.txt")

# Geçici klasöre güvenli trainer yolu
TRAINER_PATH = os.path.join(tempfile.gettempdir(), "trainer_safe.yml")

# Haarcascade yükle (yine geçici yoldan güvenli)
HAAR_TEMP_PATH = os.path.join(tempfile.gettempdir(), "haarcascade_safe.xml")
shutil.copyfile(HAAR_PATH, HAAR_TEMP_PATH)

face_cascade = cv2.CascadeClassifier(HAAR_TEMP_PATH)
if face_cascade.empty():
    print(f"❌ Haarcascade yüklenemedi! Yol: {HAAR_TEMP_PATH}")
    exit()

# Veritabanı bağlantısı
try:
    conn = mysql.connector.connect(
        host="localhost",
        user="root_user",
        password="Root1234!",
        database="github_web_db"  # Veritabanı adını buraya ekleyin
    )
    cursor = conn.cursor()
    cursor.execute("SELECT id, photo_path FROM employees")
    records = cursor.fetchall()
except Exception as e:
    print(f"❌ Veritabanı bağlantı hatası: {e}")
    exit()

faces, ids = [], []
cursor.execute("DELETE FROM faces")

for emp_id, photo_path in records:
    path = (photo_path or "").strip()
    if not os.path.exists(path):
        print(f"📂 Dosya bulunamadı: {path}")
        continue

    try:
        img = Image.open(path).convert("L")
        img_np = np.array(img, "uint8")
        detected_faces = face_cascade.detectMultiScale(img_np, 1.1, 5)

        if len(detected_faces) == 0:
            print(f"⛔ Yüz bulunamadı: {path}")
            continue

        for (x, y, w, h) in detected_faces:
            face = cv2.resize(img_np[y:y+h, x:x+w], (200, 200))
            faces.append(face)
            ids.append(emp_id)
            print(f"✅ Yüz işlendi: {path}")

            encoding = json.dumps(face.flatten().tolist())
            cursor.execute("INSERT INTO faces (employee_id, encoding) VALUES (%s, %s)", (emp_id, encoding))

    except Exception as e:
        print(f"❌ İşleme hatası ({path}): {e}")

if not faces:
    print("⚠️ Eğitim yapılacak yüz bulunamadı.")
    conn.commit()
    conn.close()
    exit()

recognizer = cv2.face.LBPHFaceRecognizer_create()
recognizer.train(faces, np.array(ids))

# trainer.yml geçici yola güvenle kaydedilir
recognizer.save(TRAINER_PATH)
print(f"✅ trainer.yml kaydedildi: {TRAINER_PATH}")

conn.commit()
conn.close()

with open(LABELS_MAP_PATH, "w", encoding="utf-8") as f:
    for emp_id, photo_path in records:
        f.write(f"{emp_id},{photo_path}\n")
