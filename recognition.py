import cv2
import os
import time
import sys
import tempfile
import shutil

# Geçici dizinleri kullan

TEMP_DIR = tempfile.gettempdir()
FACES_DIR = os.path.join(TEMP_DIR, "faces_temp")
HAAR_ORIGINAL_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "haarcascade_frontalface_default.xml")
HAAR_TEMP_PATH = os.path.join(TEMP_DIR, "haarcascade_safe.xml")

# Haarcascade'ı geçici dizine kopyala
if not os.path.exists(HAAR_ORIGINAL_PATH):
    print(f"❌ Haarcascade XML bulunamadı!\nBeklenen yol: {HAAR_ORIGINAL_PATH}")
    sys.exit()

shutil.copyfile(HAAR_ORIGINAL_PATH, HAAR_TEMP_PATH)

def capture_faces(person_name, save_dir=FACES_DIR, count=50):
    cam = cv2.VideoCapture(0)
    if not cam.isOpened():
        print("❌ Kamera açılamadı!")
        return

    face_cascade = cv2.CascadeClassifier(HAAR_TEMP_PATH)
    if face_cascade.empty():
        print(f"❌ Haarcascade yüklenemedi! Geçici yol: {HAAR_TEMP_PATH}")
        return

    person_folder = os.path.join(save_dir, person_name)
    os.makedirs(person_folder, exist_ok=True)
    print(f"📁 Yüzler geçici olarak buraya kaydedilecek: {person_folder}")

    i = 0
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
            print(f"✅ Kaydedildi: {filepath}")
            i += 1
            time.sleep(0.3)

        cv2.imshow('Kamera - ESC ile çık', frame)
        if cv2.waitKey(1) & 0xFF == 27:
            break

    cam.release()
    cv2.destroyAllWindows()
    print("🎉 Toplama tamamlandı.")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("❌ Kişi adı parametresi eksik!")
    else:
        name = sys.argv[1]
        capture_faces(name)
