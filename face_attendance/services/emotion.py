from __future__ import annotations

import logging
import shutil
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Optional

import cv2

from face_attendance.config import EMOTION_ASSETS_DIR, HAAR_SAFE_PATH, ensure_storage_layout

try:
    import fer.fer as fer_module
    from fer.fer import FER
except ImportError:  # pragma: no cover - optional runtime dependency
    fer_module = None
    FER = None

LOGGER = logging.getLogger(__name__)


@dataclass
class EmotionResult:
    label: str
    score: float
    scores: Dict[str, float]


class EmotionAnalyzer:
    def __init__(self) -> None:
        self._detector = None
        if not FER or not fer_module:
            return

        ensure_storage_layout()
        self._prepare_ascii_assets()

        try:
            self._detector = FER(cascade_file=str(HAAR_SAFE_PATH), mtcnn=False)
        except Exception as exc:
            LOGGER.warning("Emotion analyzer disabled: %s", exc)
            self._detector = None

    @property
    def available(self) -> bool:
        return self._detector is not None

    def analyze(self, face_bgr) -> Optional[EmotionResult]:
        if not self._detector:
            return None

        rgb_face = cv2.cvtColor(face_bgr, cv2.COLOR_BGR2RGB)
        detections = self._detector.detect_emotions(rgb_face)
        if not detections:
            return None

        scores = detections[0].get("emotions", {})
        if not scores:
            return None

        label, score = max(scores.items(), key=lambda item: item[1])
        return EmotionResult(label=label, score=float(score), scores=scores)

    def _prepare_ascii_assets(self) -> None:
        model_names = ("emotion_model_quantized.tflite", "emotion_model.hdf5")
        copied_assets = {}

        for model_name in model_names:
            source_path = Path(fer_module.pkg_resources.resource_filename("fer", f"data/{model_name}"))
            if not source_path.exists():
                continue

            target_path = EMOTION_ASSETS_DIR / model_name
            if not target_path.exists():
                shutil.copyfile(source_path, target_path)
            copied_assets[model_name] = target_path

        original_resource_filename = fer_module.pkg_resources.resource_filename

        def ascii_resource_filename(package_or_requirement, resource_name):
            mapped_name = Path(resource_name).name
            if package_or_requirement == "fer" and mapped_name in copied_assets:
                return str(copied_assets[mapped_name])
            return original_resource_filename(package_or_requirement, resource_name)

        fer_module.pkg_resources.resource_filename = ascii_resource_filename
