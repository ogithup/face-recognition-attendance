# ✅ db_utils.py (yeni)
import mysql.connector

def is_person_in_db(name):
    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root_user",
            password="Root1234!",
            database="github_web_db"
        )
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM employees WHERE name = %s", (name,))
        result = cursor.fetchone()[0]
        conn.close()
        return result > 0
    except Exception as e:
        print("❌ Veritabanı kontrol hatası:", e)
        return False