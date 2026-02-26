from django.core.management.base import BaseCommand

from core.models import Announcement, Attendance, Class, Marks, Student, Teacher


class Command(BaseCommand):
    help = 'Seed demo data for Smart School Management System.'

    def handle(self, *args, **options):
        teacher, _ = Teacher.objects.get_or_create(name='Ayesha Khan', subject='Mathematics')
        class_a, _ = Class.objects.get_or_create(name='Class 10A', assigned_teacher=teacher)
        student, _ = Student.objects.get_or_create(
            roll_no='10A-001',
            defaults={
                'name': 'Ali Raza',
                'class_name': class_a,
                'parent_contact': '03001234567',
                'fee_status': 'Paid',
                'attendance_percentage': 95,
                'image': 'students/default.jpg',
            },
        )
        Marks.objects.get_or_create(student=student, subject='Mathematics', exam_type='Midterm', defaults={'marks': 82})
        Attendance.objects.get_or_create(student=student, status='Present')
        Announcement.objects.get_or_create(title='Welcome', message='Welcome to the AI integrated smart school portal.')
        self.stdout.write(self.style.SUCCESS('Demo data added successfully.'))
