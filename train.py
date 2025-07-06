# ✅ train.py (optimize incremental eğitim destekli)
import cv2
import numpy as np
import os
from PIL import Image
import mysql.connector
import json
import shutil
from common_paths import HAAR_ORIGINAL_PATH, HAAR_SAFE_PATH, TRAINER_PATH, LABELS_MAP_PATH

# Haarcascade dosyasını güvenli yere kopyala
if not os.path.exists(HAAR_SAFE_PATH):
    shutil.copyfile(HAAR_ORIGINAL_PATH, HAAR_SAFE_PATH)

face_cascade = cv2.CascadeClassifier(HAAR_SAFE_PATH)
if face_cascade.empty():
    print(f"❌ Haarcascade yüklenemedi: {HAAR_SAFE_PATH}")
    exit()

# Veritabanı bağlantısı
try:
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="Root1234!",
        database="github_web_db"
    )
    cursor = conn.cursor()
    cursor.execute("SELECT id, photo_path FROM employees")
    records = cursor.fetchall()

    cursor.execute("SELECT DISTINCT employee_id FROM faces")
    trained_ids = {row[0] for row in cursor.fetchall()}
except Exception as e:
    print(f"❌ Veritabanı bağlantı hatası: {e}")
    exit()

faces, ids = [], []

for emp_id, photo_path in records:
    if emp_id in trained_ids:
        print(f"⏩ Zaten eğitilmiş: ID={emp_id}")
        continue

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
            print(f"✅ Yeni yüz işlendi: {path}")

            encoding = json.dumps(face.flatten().tolist())
            cursor.execute("INSERT INTO faces (employee_id, encoding) VALUES (%s, %s)", (emp_id, encoding))

    except Exception as e:
        print(f"❌ İşleme hatası ({path}): {e}")

if not faces:
    print("⚠️ Eğitilecek yeni yüz bulunamadı.")
    conn.commit()
    conn.close()
    exit()

# Mevcut model varsa incremental update yap
recognizer = cv2.face.LBPHFaceRecognizer_create()
if os.path.exists(TRAINER_PATH):
    recognizer.read(TRAINER_PATH)
    recognizer.update(faces, np.array(ids))
    print(f"🔁 Mevcut modele güncelleme yapıldı.")
else:
    recognizer.train(faces, np.array(ids))
    print(f"🆕 Yeni model eğitildi.")

recognizer.save(TRAINER_PATH)
print(f"✅ Model kaydedildi: {TRAINER_PATH}")

conn.commit()
conn.close()

# Etiket eşlemesi
with open(LABELS_MAP_PATH, "w", encoding="utf-8") as f:
    for emp_id, photo_path in records:
        f.write(f"{emp_id},{photo_path}\n")
