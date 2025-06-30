import os

# Unicode sorunu yaşamamak için sabit İngilizce bir yol kullan
APP_FOLDER = r"C:\FaceRecognitionApp"
os.makedirs(APP_FOLDER, exist_ok=True)

# Ortak yollar
FACES_DIR = os.path.join(APP_FOLDER, "faces_temp")
EXCEL_PATH = os.path.join(APP_FOLDER, "employees_temp.xlsx")
TRAINER_PATH = os.path.join(APP_FOLDER, "trainer_safe.yml")
HAAR_SAFE_PATH = os.path.join(APP_FOLDER, "haarcascade_safe.xml")
HAAR_ORIGINAL_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "haarcascade_frontalface_default.xml")
LABELS_MAP_PATH = os.path.join(APP_FOLDER, "labels_map.txt")
