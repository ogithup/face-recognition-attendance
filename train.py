from face_attendance.services.trainer import train_model


if __name__ == "__main__":
    trained_count = train_model()
    print(f"Islenen yeni yuz sayisi: {trained_count}")
