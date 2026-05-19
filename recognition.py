from face_attendance.services.capture import capture_faces_and_save_excel


if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        raise SystemExit("Kullanim: python recognition.py <isim>")
    capture_faces_and_save_excel(sys.argv[1])
