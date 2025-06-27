# excel_to_temp_excel.py (Excel'e yazmak için geçici klasör versiyonu)
import os
import openpyxl
import tempfile

# Geçici klasör tanımı
TEMP_DIR = tempfile.gettempdir()
faces_dir = os.path.join(TEMP_DIR, "faces_temp")
excel_path = os.path.join(TEMP_DIR, "employees_temp.xlsx")

wb = openpyxl.Workbook()
sheet = wb.active
sheet.append(["name", "photo_path"])

for person_name in os.listdir(faces_dir):
    person_path = os.path.join(faces_dir, person_name)
    if os.path.isdir(person_path):
        for filename in os.listdir(person_path):
            if filename.lower().endswith((".jpg", ".jpeg", ".png")):
                full_path = os.path.join(person_path, filename)
                sheet.append([person_name, full_path])
                print(f"✅ Excel'e eklendi: {person_name} - {full_path}")

wb.save(excel_path)
print(f"\n✅ Excel dosyası oluşturuldu: {excel_path}")