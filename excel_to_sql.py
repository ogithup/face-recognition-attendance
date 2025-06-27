import os
import openpyxl


# Ana klasör (kişiye özel klasörler burada)
faces_dir = r"C:\Users\OUZ~1\Desktop\project3\faces"
excel_path = r"C:\Users\OUZ~1\Desktop\project3\employees.xlsx"

# 1. Excel dosyasını oluştur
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
