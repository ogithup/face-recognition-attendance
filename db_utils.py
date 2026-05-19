from face_attendance.database import ensure_database_schema, person_exists


def is_person_in_db(name):
    ensure_database_schema()
    return person_exists(name)
