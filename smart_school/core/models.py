from django.db import models
from django.utils import timezone


class Teacher(models.Model):
    name = models.CharField(max_length=120)
    subject = models.CharField(max_length=120)

    def __str__(self):
        return f"{self.name} ({self.subject})"


class Class(models.Model):
    name = models.CharField(max_length=80, unique=True)
    assigned_teacher = models.ForeignKey(Teacher, on_delete=models.SET_NULL, null=True, related_name='assigned_classes')

    def __str__(self):
        return self.name


class Student(models.Model):
    FEE_STATUS_CHOICES = [('Paid', 'Paid'), ('Unpaid', 'Unpaid')]

    name = models.CharField(max_length=120)
    roll_no = models.CharField(max_length=20, unique=True)
    class_name = models.ForeignKey(Class, on_delete=models.CASCADE, related_name='students')
    parent_contact = models.CharField(max_length=20)
    fee_status = models.CharField(max_length=10, choices=FEE_STATUS_CHOICES, default='Unpaid')
    attendance_percentage = models.FloatField(default=0)
    image = models.ImageField(upload_to='students/')
    face_encoding = models.JSONField(null=True, blank=True)

    def __str__(self):
        return f"{self.roll_no} - {self.name}"

    def recalculate_attendance(self):
        total = self.attendances.count()
        present = self.attendances.filter(status='Present').count()
        self.attendance_percentage = round((present / total) * 100, 2) if total else 0
        self.save(update_fields=['attendance_percentage'])


class Schedule(models.Model):
    DAY_CHOICES = [
        ('Monday', 'Monday'),
        ('Tuesday', 'Tuesday'),
        ('Wednesday', 'Wednesday'),
        ('Thursday', 'Thursday'),
        ('Friday', 'Friday'),
        ('Saturday', 'Saturday'),
    ]

    class_name = models.ForeignKey(Class, on_delete=models.CASCADE, related_name='schedules')
    subject = models.CharField(max_length=120)
    day = models.CharField(max_length=10, choices=DAY_CHOICES)
    time = models.TimeField()

    def __str__(self):
        return f"{self.class_name.name} - {self.subject} ({self.day})"


class Attendance(models.Model):
    STATUS_CHOICES = [('Present', 'Present'), ('Absent', 'Absent')]

    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='attendances')
    date = models.DateField(default=timezone.now)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES)

    class Meta:
        unique_together = ('student', 'date')
        ordering = ['-date']

    def __str__(self):
        return f"{self.student.name} - {self.date} - {self.status}"


class Marks(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='marks')
    subject = models.CharField(max_length=120)
    marks = models.FloatField()
    exam_type = models.CharField(max_length=50)

    def __str__(self):
        return f"{self.student.name} - {self.subject} - {self.marks}"


class Prediction(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='predictions')
    predicted_score = models.FloatField()
    at_risk = models.BooleanField(default=False)
    generated_date = models.DateField(default=timezone.now)

    class Meta:
        ordering = ['-generated_date']


class Announcement(models.Model):
    title = models.CharField(max_length=200)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title
