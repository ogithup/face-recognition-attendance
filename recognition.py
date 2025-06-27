import cv2
import os
import time
import sys

def capture_faces(person_name, save_dir=r"C:\Users\OUZ~1\Desktop\project3\faces", count=50):
    cam = cv2.VideoCapture(0)
    if not cam.isOpened():
        print("❌ Kamera açılamadı!")
        return

    haar_path = r"C:\Users\OUZ~1\Desktop\project3\haarcascade_frontalface_default.xml"
    face_cascade = cv2.CascadeClassifier(haar_path)
    if face_cascade.empty():
        print(f"❌ Haarcascade dosyası yüklenemedi! Yol: {haar_path}")
        return

    person_folder = os.path.join(save_dir, person_name)
    os.makedirs(person_folder, exist_ok=True)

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
            cv2.rectangle(frame, (x, y), (x+w, y+h), (255, 0, 0), 2)
            time.sleep(0.5)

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