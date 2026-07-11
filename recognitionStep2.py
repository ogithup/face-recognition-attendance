from face_attendance.services.live_recognition import run_live_recognition


if __name__ == "__main__":
    import sys

    selected_camera_index = int(sys.argv[1]) if len(sys.argv) >= 2 else 0
    run_live_recognition(camera_index=selected_camera_index)
