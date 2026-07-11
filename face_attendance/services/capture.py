from __future__ import annotations

import shutil
import sys
import time
from typing import List

import cv2
import openpyxl

from face_attendance.config import EXCEL_PATH, FACES_DIR, HAAR_ORIGINAL_PATH, HAAR_SAFE_PATH, ensure_storage_layout
from face_attendance.database import person_exists
from face_attendance.services.camera import open_camera


def capture_faces_and_save_excel(person_name: str, count: int = 50, camera_index: int = 0) -> List[str]:
    ensure_storage_layout()
    _prepare_haar()

    normalized_name = person_name.strip()
    if not normalized_name:
        raise ValueError("Kullanici adi bos olamaz.")
    if person_exists(normalized_name):
        raise ValueError(f"'{normalized_name}' zaten veritabaninda kayitli.")

    cam = open_camera(camera_index)

    face_cascade = cv2.CascadeClassifier(str(HAAR_SAFE_PATH))
    if face_cascade.empty():
        raise RuntimeError(f"Haarcascade yuklenemedi: {HAAR_SAFE_PATH}")

    person_folder = FACES_DIR / normalized_name
    person_folder.mkdir(parents=True, exist_ok=True)

    photo_paths: List[str] = []
    index = 0

    print(f"{normalized_name} icin yuz verisi toplaniyor. Kamera: {camera_index}. ESC ile cikabilirsiniz.")
    try:
        while index < count:
            ok, frame = cam.read()
            if not ok:
                continue

            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = face_cascade.detectMultiScale(gray, scaleFactor=1.3, minNeighbors=5)

            for (x, y, w, h) in faces:
                face_img = gray[y : y + h, x : x + w]
                face_img = cv2.resize(face_img, (200, 200))
                filepath = person_folder / f"{normalized_name}_{index:03d}.jpg"
                cv2.imwrite(str(filepath), face_img)
                photo_paths.append(str(filepath))
                index += 1
                time.sleep(0.15)
                if index >= count:
                    break

            cv2.imshow("Yuz Kayit - ESC ile cik", frame)
            if cv2.waitKey(1) & 0xFF == 27:
                break
    finally:
        cam.release()
        cv2.destroyAllWindows()

    if not photo_paths:
        raise RuntimeError("Kaydedilen yuz goruntusu olusmadi.")

    write_to_excel(normalized_name, photo_paths)
    return photo_paths


def write_to_excel(person_name: str, photo_paths: List[str]) -> None:
    ensure_storage_layout()
    if EXCEL_PATH.exists():
        workbook = openpyxl.load_workbook(EXCEL_PATH)
        sheet = workbook.active
    else:
        workbook = openpyxl.Workbook()
        sheet = workbook.active
        sheet.append(["name", "photo_path"])

    for path in photo_paths:
        sheet.append([person_name, path])

    workbook.save(EXCEL_PATH)


def _prepare_haar() -> None:
    if not HAAR_ORIGINAL_PATH.exists():
        raise FileNotFoundError(f"Haarcascade XML bulunamadi: {HAAR_ORIGINAL_PATH}")
    shutil.copyfile(HAAR_ORIGINAL_PATH, HAAR_SAFE_PATH)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit("Kullanim: python recognition.py <isim> [kamera_index]")

    selected_camera_index = int(sys.argv[2]) if len(sys.argv) >= 3 else 0
    capture_faces_and_save_excel(sys.argv[1], camera_index=selected_camera_index)
