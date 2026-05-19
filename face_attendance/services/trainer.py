from __future__ import annotations

import json
import shutil

import cv2
import numpy as np
from PIL import Image

from face_attendance.config import HAAR_ORIGINAL_PATH, HAAR_SAFE_PATH, LABELS_MAP_PATH, TRAINER_PATH, ensure_storage_layout
from face_attendance.database import ensure_database_schema, get_connection


def train_model() -> int:
    ensure_storage_layout()
    ensure_database_schema()
    _prepare_haar()

    face_cascade = cv2.CascadeClassifier(str(HAAR_SAFE_PATH))
    if face_cascade.empty():
        raise RuntimeError(f"Haarcascade yuklenemedi: {HAAR_SAFE_PATH}")

    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT id, photo_path FROM employees")
        records = cursor.fetchall()

        cursor.execute("SELECT DISTINCT employee_id FROM faces")
        trained_ids = {row[0] for row in cursor.fetchall()}

        faces = []
        ids = []

        for emp_id, photo_path in records:
            if emp_id in trained_ids:
                continue

            image_path = (photo_path or "").strip()
            if not image_path:
                continue

            try:
                img = Image.open(image_path).convert("L")
            except FileNotFoundError:
                continue

            img_np = np.array(img, dtype="uint8")
            detected_faces = face_cascade.detectMultiScale(img_np, scaleFactor=1.1, minNeighbors=5)
            if len(detected_faces) == 0:
                continue

            for (x, y, w, h) in detected_faces:
                face = cv2.resize(img_np[y : y + h, x : x + w], (200, 200))
                faces.append(face)
                ids.append(emp_id)

                encoding = json.dumps(face.flatten().tolist())
                cursor.execute(
                    "INSERT INTO faces (employee_id, encoding) VALUES (%s, %s)",
                    (emp_id, encoding),
                )

        if not faces:
            conn.commit()
            return 0

        recognizer = cv2.face.LBPHFaceRecognizer_create()
        if TRAINER_PATH.exists():
            recognizer.read(str(TRAINER_PATH))
            recognizer.update(faces, np.array(ids))
        else:
            recognizer.train(faces, np.array(ids))

        recognizer.save(str(TRAINER_PATH))
        _write_labels(records)
        conn.commit()
        return len(faces)
    finally:
        cursor.close()
        conn.close()


def _prepare_haar() -> None:
    shutil.copyfile(HAAR_ORIGINAL_PATH, HAAR_SAFE_PATH)


def _write_labels(records) -> None:
    with LABELS_MAP_PATH.open("w", encoding="utf-8") as file:
        for emp_id, photo_path in records:
            file.write(f"{emp_id},{photo_path}\n")


if __name__ == "__main__":
    count = train_model()
    if count == 0:
        print("Egitilecek yeni yuz bulunamadi.")
    else:
        print(f"Model guncellendi. Islenen yuz sayisi: {count}")
