from django.contrib import admin

from .models import Announcement, Attendance, Class, Marks, Prediction, Schedule, Student, Teacher

admin.site.register(Student)
admin.site.register(Teacher)
admin.site.register(Class)
admin.site.register(Schedule)
admin.site.register(Attendance)
admin.site.register(Marks)
admin.site.register(Prediction)
admin.site.register(Announcement)
