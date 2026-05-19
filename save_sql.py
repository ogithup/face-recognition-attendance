from face_attendance.services.sql_sync import sync_excel_to_database


if __name__ == "__main__":
    inserted_count = sync_excel_to_database()
    print(f"Eklenen yeni calisan kaydi: {inserted_count}")
