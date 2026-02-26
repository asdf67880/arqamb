from django import forms

from .models import Announcement, Attendance, Class, Marks, Schedule, Student, Teacher


class StudentForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = ['name', 'roll_no', 'class_name', 'parent_contact', 'fee_status', 'image']


class TeacherForm(forms.ModelForm):
    class Meta:
        model = Teacher
        fields = ['name', 'subject']


class ClassForm(forms.ModelForm):
    class Meta:
        model = Class
        fields = ['name', 'assigned_teacher']


class ScheduleForm(forms.ModelForm):
    class Meta:
        model = Schedule
        fields = ['class_name', 'subject', 'day', 'time']
        widgets = {'time': forms.TimeInput(attrs={'type': 'time'})}


class MarksForm(forms.ModelForm):
    class Meta:
        model = Marks
        fields = ['student', 'subject', 'marks', 'exam_type']


class AttendanceForm(forms.ModelForm):
    class Meta:
        model = Attendance
        fields = ['student', 'date', 'status']
        widgets = {'date': forms.DateInput(attrs={'type': 'date'})}


class AnnouncementForm(forms.ModelForm):
    class Meta:
        model = Announcement
        fields = ['title', 'message']
