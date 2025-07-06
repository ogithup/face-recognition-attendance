# ✅ recognition.py
import cv2
import os
import time
import sys
import shutil
import openpyxl
from common_paths import FACES_DIR, HAAR_ORIGINAL_PATH, HAAR_SAFE_PATH, EXCEL_PATH
from db_utils import is_person_in_db

# Haarcascade kontrol ve kopyalama
if not os.path.exists(HAAR_ORIGINAL_PATH):
    print(f"❌ Haarcascade XML bulunamadı!\nBeklenen yol: {HAAR_ORIGINAL_PATH}")
    sys.exit()

shutil.copyfile(HAAR_ORIGINAL_PATH, HAAR_SAFE_PATH)

def capture_faces_and_save_excel(person_name, save_dir=FACES_DIR, count=50):
    # Zaten var mı kontrol
    if is_person_in_db(person_name):
        print(f"⚠️ '{person_name}' zaten veritabanında kayıtlı!")
        return

    # Kamera aç
    cam = cv2.VideoCapture(0)
    if not cam.isOpened():
        print("❌ Kamera açılamadı!")
        return

    face_cascade = cv2.CascadeClassifier(HAAR_SAFE_PATH)
    if face_cascade.empty():
        print(f"❌ Haarcascade yüklenemedi! Yol: {HAAR_SAFE_PATH}")
        return

    # Kişi klasörü oluştur
    person_folder = os.path.join(save_dir, person_name)
    os.makedirs(person_folder)
    print(f"📁 Yüzler buraya kaydedilecek: {person_folder}")

    i = 0
    photo_paths = []
    print(f"📷 {person_name} için yüz verisi toplanıyor... ESC ile çıkabilirsin.")
    while i < count:
        ret, frame = cam.read()
        if not ret:
            continue

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.3, 5)

        for (x, y, w, h) in faces:
            face_img = gray[y:y+h, x:x+w]
            face_img = cv2.resize(face_img, (200, 200))
            filepath = os.path.join(person_folder, f'{person_name}_{i}.jpg')
            cv2.imwrite(filepath, face_img)
            photo_paths.append(filepath)
            print(f"✅ Kaydedildi: {filepath}")
            i += 1
            time.sleep(0.3)

        cv2.imshow('Kamera - ESC ile çık', frame)
        if cv2.waitKey(1) & 0xFF == 27:
            break

    cam.release()
    cv2.destroyAllWindows()
    print("🎉 Yüz toplama tamamlandı.")

    # Excel'e yaz
    write_to_excel(person_name, photo_paths)

def write_to_excel(person_name, photo_paths):
    os.makedirs(os.path.dirname(EXCEL_PATH), exist_ok=True)

    if os.path.exists(EXCEL_PATH):
        wb = openpyxl.load_workbook(EXCEL_PATH)
        sheet = wb.active
    else:
        wb = openpyxl.Workbook()
        sheet = wb.active
        sheet.append(["name", "photo_path"])

    for path in photo_paths:
        sheet.append([person_name, path])
        print(f"✅ Excel'e eklendi: {person_name} - {path}")

    wb.save(EXCEL_PATH)
    print(f"\n📁 Excel dosyası güncellendi: {EXCEL_PATH}")

# CLI çalıştırma
if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("❌ Kişi adı parametresi eksik! Örn: python recognition.py ali")
    else:
        name = sys.argv[1]
        capture_faces_and_save_excel(name)
