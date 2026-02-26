# Smart School Management System (AI Integrated)

## Folder Structure
```text
smart_school/
├── core/
│   ├── management/commands/seed_demo_data.py
│   ├── migrations/0001_initial.py
│   ├── admin.py
│   ├── ai_utils.py
│   ├── apps.py
│   ├── forms.py
│   ├── models.py
│   ├── urls.py
│   └── views.py
├── fixtures/demo_data.json
├── media/students/default.jpg
├── smart_school/
│   ├── asgi.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── static/
│   ├── css/styles.css
│   └── js/main.js
├── templates/
│   ├── admin_portal/*.html
│   ├── registration/*.html
│   ├── student_portal/*.html
│   ├── teacher_portal/*.html
│   ├── base.html
│   └── home.html
├── manage.py
└── requirements.txt
```

## Installation Guide
1. `python3.10 -m venv .venv`
2. `source .venv/bin/activate` (Linux/macOS) or `.venv\Scripts\activate` (Windows)
3. `pip install -r requirements.txt`
4. `python manage.py migrate`
5. `python manage.py createsuperuser`
6. `python manage.py loaddata fixtures/demo_data.json`
7. `python manage.py runserver`

### Register student images
- Open Admin -> Students and upload an image file per student.
- Save student; `encode_student_face` runs automatically and stores encoding in `face_encoding`.

### Run face recognition attendance
- Login as Admin and open **Attendance** page.
- Click **Run Face Attendance**.
- Camera opens with OpenCV; matching face marks present attendance and recalculates percentage.

### Generate prediction
- Login as Student and open **Performance Prediction**.
- Click **Generate Prediction**.
- RandomForest model trains on marks + attendance and stores `Prediction`.

## SRS (Software Requirements Specification)

### 1. Introduction
The Smart School Management System is a Django-based, AI-enabled platform that supports school operations including student/teacher administration, scheduling, attendance, examinations, fee management, and predictive analytics.

### 2. Functional Requirements
- FR1: User authentication with login/logout.
- FR2: Role-based access for Admin, Teacher, Student.
- FR3: Admin CRUD for students, teachers, classes, schedules, marks, announcements.
- FR4: Fee status management (Paid/Unpaid).
- FR5: Teacher class/schedule/attendance visibility.
- FR6: Teacher exam marks entry and PDF report card generation.
- FR7: Student profile, marks, attendance, fee status, predictions.
- FR8: Face-recognition attendance with duplicate prevention per day.
- FR9: Performance prediction with at-risk classification.

### 3. Non-Functional Requirements
- NFR1: Responsive UI using Bootstrap 5.
- NFR2: Local deployment on localhost.
- NFR3: SQLite persistence and schema integrity.
- NFR4: Maintainable MVC pattern via Django app structure.
- NFR5: Error messaging for failed AI operations.

### 4. System Architecture
- Presentation Layer: Django templates (Bootstrap).
- Application Layer: Django views/forms/business logic.
- AI Layer: `ai_utils.py` for face encoding/attendance and ML prediction.
- Data Layer: SQLite with Django ORM models and migrations.

### 5. Use Case Description
- Admin logs in, manages master data, triggers face-attendance, posts announcements.
- Teacher logs in, checks classes, enters marks, generates report cards.
- Student/Parent logs in, reviews profile/performance and triggers prediction.

## ERD Explanation

### Entities and Primary Keys
- Student(`id`)
- Teacher(`id`)
- Class(`id`)
- Schedule(`id`)
- Attendance(`id`)
- Marks(`id`)
- Prediction(`id`)
- Announcement(`id`)

### Foreign Keys
- Student.`class_name` → Class.`id`
- Class.`assigned_teacher` → Teacher.`id`
- Schedule.`class_name` → Class.`id`
- Attendance.`student` → Student.`id`
- Marks.`student` → Student.`id`
- Prediction.`student` → Student.`id`

### Relationships
- One Teacher to many Classes.
- One Class to many Students.
- One Class to many Schedules.
- One Student to many Attendance entries.
- One Student to many Marks entries.
- One Student to many Predictions.
- Announcements are global and independent.
