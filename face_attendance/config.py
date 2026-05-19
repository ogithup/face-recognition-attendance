import os
from pathlib import Path

APP_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_STORAGE_ROOT = Path(os.getenv("FACE_APP_STORAGE_DIR", r"C:\FaceAttendanceData"))
STORAGE_DIR = DEFAULT_STORAGE_ROOT
LEGACY_STORAGE_DIR = APP_ROOT / "storage"
FACES_DIR = STORAGE_DIR / "faces"
EMOTION_ASSETS_DIR = STORAGE_DIR / "emotion_assets"
EXCEL_PATH = STORAGE_DIR / "employees.xlsx"
TRAINER_PATH = STORAGE_DIR / "trainer.yml"
HAAR_SAFE_PATH = STORAGE_DIR / "haarcascade_frontalface_default.xml"
HAAR_ORIGINAL_PATH = APP_ROOT / "haarcascade_frontalface_default.xml"
LABELS_MAP_PATH = STORAGE_DIR / "labels_map.txt"
LEGACY_EXCEL_PATH = LEGACY_STORAGE_DIR / "employees.xlsx"

DB_CONFIG = {
    "host": os.getenv("FACE_APP_DB_HOST", "localhost"),
    "user": os.getenv("FACE_APP_DB_USER", "root"),
    "password": os.getenv("FACE_APP_DB_PASSWORD", ""),
    "database": os.getenv("FACE_APP_DB_NAME", "github_web_db"),
}


def ensure_storage_layout() -> None:
    STORAGE_DIR.mkdir(parents=True, exist_ok=True)
    FACES_DIR.mkdir(parents=True, exist_ok=True)
    EMOTION_ASSETS_DIR.mkdir(parents=True, exist_ok=True)


def get_active_excel_path() -> Path:
    if EXCEL_PATH.exists():
        return EXCEL_PATH
    if LEGACY_EXCEL_PATH.exists():
        return LEGACY_EXCEL_PATH
    return EXCEL_PATH
