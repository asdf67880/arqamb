from __future__ import annotations

from datetime import date
from typing import Optional

import numpy as np
from django.contrib import messages
from sklearn.ensemble import RandomForestRegressor

from .models import Attendance, Prediction, Student


def encode_student_face(student: Student) -> Optional[list[float]]:
    import face_recognition

    if not student.image:
        return None
    image = face_recognition.load_image_file(student.image.path)
    encodings = face_recognition.face_encodings(image)
    if not encodings:
        return None
    encoding = encodings[0].tolist()
    student.face_encoding = encoding
    student.save(update_fields=['face_encoding'])
    return encoding


def mark_attendance_with_camera(request=None):
    import cv2
    import face_recognition

    students = Student.objects.exclude(face_encoding__isnull=True)
    known_encodings = [np.array(s.face_encoding) for s in students]
    known_students = list(students)

    if not known_students:
        if request:
            messages.error(request, 'No encoded faces found. Encode student photos first.')
        return {'status': 'error', 'message': 'No encoded faces found'}

    camera = cv2.VideoCapture(0)
    identified = None
    success = False

    while True:
        ret, frame = camera.read()
        if not ret:
            break

        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        locations = face_recognition.face_locations(rgb_frame)
        encodings = face_recognition.face_encodings(rgb_frame, locations)

        for face_encoding in encodings:
            matches = face_recognition.compare_faces(known_encodings, face_encoding)
            distances = face_recognition.face_distance(known_encodings, face_encoding)
            if len(distances) == 0:
                continue
            best_idx = int(np.argmin(distances))
            if matches[best_idx]:
                identified = known_students[best_idx]
                attendance, created = Attendance.objects.get_or_create(
                    student=identified,
                    date=date.today(),
                    defaults={'status': 'Present'},
                )
                if not created and attendance.status != 'Present':
                    attendance.status = 'Present'
                    attendance.save(update_fields=['status'])
                identified.recalculate_attendance()
                success = True
                break

        cv2.imshow('Smart Attendance - Press q to quit', frame)
        if success or cv2.waitKey(1) & 0xFF == ord('q'):
            break

    camera.release()
    cv2.destroyAllWindows()

    if success and identified:
        msg = f'Attendance marked for {identified.name}.'
        if request:
            messages.success(request, msg)
        return {'status': 'success', 'message': msg, 'student': identified.name}

    msg = 'Face not matched or attendance already marked.'
    if request:
        messages.error(request, msg)
    return {'status': 'error', 'message': msg}


def generate_student_prediction(student: Student) -> Optional[Prediction]:
    marks_qs = student.marks.all()
    if marks_qs.count() < 2:
        return None

    X, y = [], []
    for mark in marks_qs:
        X.append([student.attendance_percentage, mark.marks])
        y.append(mark.marks)

    model = RandomForestRegressor(n_estimators=100, random_state=42)
    model.fit(np.array(X), np.array(y))

    predicted_score = float(model.predict(np.array([[student.attendance_percentage, np.mean(y)]]))[0])
    at_risk = predicted_score < 40 or student.attendance_percentage < 60

    prediction = Prediction.objects.create(
        student=student,
        predicted_score=round(predicted_score, 2),
        at_risk=at_risk,
    )
    return prediction
