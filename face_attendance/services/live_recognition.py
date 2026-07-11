from __future__ import annotations

import logging
import shutil
from typing import Dict

import cv2

from face_attendance.config import HAAR_ORIGINAL_PATH, HAAR_SAFE_PATH, TRAINER_PATH
from face_attendance.database import ensure_database_schema, get_connection
from face_attendance.services.camera import open_camera
from face_attendance.services.emotion import EmotionAnalyzer

LOGGER = logging.getLogger(__name__)


def run_live_recognition(confidence_threshold: float = 55.0, camera_index: int = 0) -> None:
    ensure_database_schema()
    if not TRAINER_PATH.exists():
        raise FileNotFoundError(f"Model dosyasi bulunamadi: {TRAINER_PATH}")

    _prepare_haar()

    face_cascade = cv2.CascadeClassifier(str(HAAR_SAFE_PATH))
    if face_cascade.empty():
        raise RuntimeError(f"Haarcascade yuklenemedi: {HAAR_SAFE_PATH}")

    recognizer = cv2.face.LBPHFaceRecognizer_create()
    recognizer.read(str(TRAINER_PATH))

    people = _load_people()
    emotion_analyzer = EmotionAnalyzer()
    if not emotion_analyzer.available:
        LOGGER.warning("Emotion analysis is unavailable. Live recognition will continue without emotion scores.")
    attendance_cache = set()

    cap = open_camera(camera_index)

    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                continue

            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = face_cascade.detectMultiScale(gray, scaleFactor=1.3, minNeighbors=5)

            for (x, y, w, h) in faces:
                face_gray = cv2.resize(gray[y : y + h, x : x + w], (200, 200))
                face_bgr = frame[y : y + h, x : x + w]
                label, confidence = recognizer.predict(face_gray)
                label_exists = label in people
                recognized = confidence < confidence_threshold and label_exists
                name = people.get(label, "Bilinmeyen") if recognized else "Bilinmeyen"

                overlay_lines = [name, f"Guven: {confidence:.1f}", f"Kamera: {camera_index}"]
                color = (0, 180, 0) if recognized else (0, 0, 255)

                if confidence < confidence_threshold and not label_exists:
                    overlay_lines.append("Model etiketi veritabaninda yok")
                    LOGGER.warning(
                        "Recognizer predicted stale employee_id=%s with confidence=%.2f; skipping attendance write.",
                        label,
                        confidence,
                    )

                emotion_result = emotion_analyzer.analyze(face_bgr) if recognized else None
                if emotion_result:
                    overlay_lines.append(
                        f"Duygu: {emotion_result.label} ({emotion_result.score * 100:.1f}%)"
                    )

                if recognized and label not in attendance_cache:
                    _save_attendance(
                        employee_id=label,
                        emotion_label=emotion_result.label if emotion_result else None,
                        emotion_score=emotion_result.score if emotion_result else None,
                    )
                    attendance_cache.add(label)

                _draw_face(frame, x, y, w, h, color, overlay_lines)

            cv2.imshow("Yuz Tanima ve Duygu Analizi", frame)
            if cv2.waitKey(1) & 0xFF == 27:
                break
    finally:
        cap.release()
        cv2.destroyAllWindows()


def _load_people() -> Dict[int, str]:
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT id, name FROM employees")
        return dict(cursor.fetchall())
    finally:
        cursor.close()
        conn.close()


def _save_attendance(employee_id: int, emotion_label: str | None, emotion_score: float | None) -> None:
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT 1 FROM employees WHERE id = %s", (employee_id,))
        if cursor.fetchone() is None:
            LOGGER.warning("Skipping attendance insert for missing employee_id=%s", employee_id)
            return

        cursor.execute(
            "SELECT 1 FROM attendance WHERE employee_id = %s AND DATE(timestamp) = CURDATE()",
            (employee_id,),
        )
        if cursor.fetchone() is None:
            cursor.execute(
                """
                INSERT INTO attendance (employee_id, emotion_label, emotion_score)
                VALUES (%s, %s, %s)
                """,
                (employee_id, emotion_label, emotion_score),
            )
            conn.commit()
    finally:
        cursor.close()
        conn.close()


def _draw_face(frame, x: int, y: int, w: int, h: int, color, lines) -> None:
    cv2.rectangle(frame, (x, y), (x + w, y + h), color, 2)
    for index, line in enumerate(lines):
        cv2.putText(
            frame,
            line,
            (x, y - 10 - (index * 22)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.65,
            color,
            2,
        )


def _prepare_haar() -> None:
    shutil.copyfile(HAAR_ORIGINAL_PATH, HAAR_SAFE_PATH)


if __name__ == "__main__":
    run_live_recognition()
