"""Recognise employees on the webcam, record their check-in and open the door."""
import datetime
import io

import cv2
import face_recognition
import mysql.connector
import numpy as np
from PIL import Image

import config
import door
import mailer


def load_known_faces(cursor):
    """Compute one face embedding per employee from the photos in the database."""
    cursor.execute("SELECT id, nom, prenom, image FROM personnel WHERE image IS NOT NULL")
    encodings, employees = [], []
    for employee_id, nom, prenom, image_data in cursor.fetchall():
        image = np.array(Image.open(io.BytesIO(image_data)).convert("RGB"))
        found = face_recognition.face_encodings(image)
        if found:
            encodings.append(found[0])
            employees.append((employee_id, f"{prenom} {nom}"))
    return encodings, employees


def record_check_in(connection, cursor, employee_id):
    """Save the first arrival of the day only."""
    now = datetime.datetime.now()
    cursor.execute(
        "SELECT EXISTS (SELECT 1 FROM pointage WHERE id = %s AND date = %s)",
        (employee_id, now.date()),
    )
    if cursor.fetchone()[0]:
        return
    cursor.execute(
        "INSERT INTO pointage (id, date, heure) VALUES (%s, %s, %s)",
        (employee_id, now.date(), now.time()),
    )
    connection.commit()


def handle_employee(connection, cursor, employee_id, name):
    record_check_in(connection, cursor, employee_id)
    is_late = datetime.datetime.now().time() > config.LATE_AFTER
    if is_late and not mailer.already_sent(name) and mailer.send_late_alert(name):
        mailer.log_sent(name)
    door.send_command("on")


def main():
    connection = mysql.connector.connect(**config.DB_CONFIG)
    cursor = connection.cursor()
    known_encodings, employees = load_known_faces(cursor)
    cap = cv2.VideoCapture(0)

    while True:
        ok, frame = cap.read()
        if not ok:
            break

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        locations = face_recognition.face_locations(rgb)
        encodings = face_recognition.face_encodings(rgb, locations)

        for (top, right, bottom, left), encoding in zip(locations, encodings):
            name = "Unknown"
            matches = face_recognition.compare_faces(known_encodings, encoding)
            if True in matches:
                employee_id, name = employees[matches.index(True)]
                handle_employee(connection, cursor, employee_id, name)

            cv2.rectangle(frame, (left, top), (right, bottom), (0, 0, 255), 2)
            cv2.putText(frame, name, (left + 6, bottom - 6),
                        cv2.FONT_HERSHEY_DUPLEX, 0.5, (255, 255, 255), 1)

        cv2.imshow("Face Recognition", frame)
        if cv2.waitKey(1) & 0xFF == ord("s"):
            break

    cap.release()
    cv2.destroyAllWindows()
    cursor.close()
    connection.close()


if __name__ == "__main__":
    main()
