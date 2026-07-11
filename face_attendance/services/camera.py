from __future__ import annotations

import platform
from typing import List

import cv2


def list_camera_options(max_index: int = 6) -> List[dict]:
    options = []
    for index in range(max_index + 1):
        capture = _create_capture(index)
        try:
            if not capture.isOpened():
                continue

            ok, _ = capture.read()
            if not ok:
                continue

            label = f"Kamera {index}"
            if index == 0:
                label = f"{label} (Varsayilan)"
            options.append({"value": index, "label": label})
        finally:
            capture.release()

    if not options:
        return [{"value": index, "label": f"Kamera {index}"} for index in range(4)]

    return options


def open_camera(camera_index: int):
    capture = _create_capture(camera_index)
    if capture.isOpened():
        return capture

    capture.release()
    raise RuntimeError(
        f"Kamera acilamadi. Secilen cihaz indeksi: {camera_index}. DroidCam kullaniyorsan dogru indeksi sectiginden emin ol."
    )


def _create_capture(camera_index: int):
    if platform.system() == "Windows":
        capture = cv2.VideoCapture(camera_index, cv2.CAP_DSHOW)
        if capture.isOpened():
            return capture
        capture.release()

    return cv2.VideoCapture(camera_index)
