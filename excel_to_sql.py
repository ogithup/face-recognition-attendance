import os
import openpyxl
from common_paths import FACES_DIR, EXCEL_PATH

# 💡 Yüz klasörü yoksa oluştur
os.makedirs(FACES_DIR, exist_ok=True)

# Excel dosyası oluştur
wb = openpyxl.Workbook()
sheet = wb.active
sheet.append(["name", "photo_path"])

# Her kişi klasöründen yüz fotoğraflarını al
for person_name in os.listdir(FACES_DIR):
    person_path = os.path.join(FACES_DIR, person_name)
    if os.path.isdir(person_path):
        for filename in os.listdir(person_path):
            if filename.lower().endswith((".jpg", ".jpeg", ".png")):
                full_path = os.path.join(person_path, filename)
                sheet.append([person_name, full_path])
                print(f"✅ Excel'e eklendi: {person_name} - {full_path}")

# Kaydet
wb.save(EXCEL_PATH)
print(f"\n✅ Excel dosyası oluşturuldu: {EXCEL_PATH}")
