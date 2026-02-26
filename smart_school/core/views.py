from io import BytesIO

from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import Group
from django.db.models import Avg
from django.http import FileResponse
from django.shortcuts import get_object_or_404, redirect, render
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

from .ai_utils import encode_student_face, generate_student_prediction, mark_attendance_with_camera
from .forms import AnnouncementForm, ClassForm, MarksForm, ScheduleForm, StudentForm, TeacherForm
from .models import Announcement, Attendance, Class, Marks, Prediction, Schedule, Student, Teacher


def is_admin(user):
    return user.is_superuser or user.groups.filter(name='Admin').exists()


def is_teacher(user):
    return user.groups.filter(name='Teacher').exists()


def is_student(user):
    return user.groups.filter(name='Student').exists()


def ensure_default_groups():
    for group_name in ['Admin', 'Teacher', 'Student']:
        Group.objects.get_or_create(name=group_name)


@login_required
def home(request):
    ensure_default_groups()
    if is_admin(request.user):
        return redirect('admin_dashboard')
    if is_teacher(request.user):
        return redirect('teacher_dashboard')
    if is_student(request.user):
        return redirect('student_dashboard')
    return render(request, 'home.html')


@login_required
@user_passes_test(is_admin)
def admin_dashboard(request):
    context = {
        'student_count': Student.objects.count(),
        'teacher_count': Teacher.objects.count(),
        'class_count': Class.objects.count(),
        'announcement_count': Announcement.objects.count(),
    }
    return render(request, 'admin_portal/dashboard.html', context)


@login_required
@user_passes_test(is_admin)
def student_list(request):
    return render(request, 'admin_portal/student_list.html', {'students': Student.objects.select_related('class_name')})


@login_required
@user_passes_test(is_admin)
def student_create(request):
    form = StudentForm(request.POST or None, request.FILES or None)
    if form.is_valid():
        student = form.save()
        encode_student_face(student)
        messages.success(request, 'Student created and face encoded (if detectable).')
        return redirect('student_list')
    return render(request, 'admin_portal/student_form.html', {'form': form, 'title': 'Add Student'})


@login_required
@user_passes_test(is_admin)
def student_update(request, pk):
    student = get_object_or_404(Student, pk=pk)
    form = StudentForm(request.POST or None, request.FILES or None, instance=student)
    if form.is_valid():
        student = form.save()
        encode_student_face(student)
        messages.success(request, 'Student updated.')
        return redirect('student_list')
    return render(request, 'admin_portal/student_form.html', {'form': form, 'title': 'Edit Student'})


@login_required
@user_passes_test(is_admin)
def student_delete(request, pk):
    get_object_or_404(Student, pk=pk).delete()
    messages.success(request, 'Student deleted.')
    return redirect('student_list')


@login_required
@user_passes_test(is_admin)
def teacher_list(request):
    return render(request, 'admin_portal/teacher_list.html', {'teachers': Teacher.objects.all()})


@login_required
@user_passes_test(is_admin)
def teacher_create(request):
    form = TeacherForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, 'Teacher added.')
        return redirect('teacher_list')
    return render(request, 'admin_portal/teacher_form.html', {'form': form, 'title': 'Add Teacher'})


@login_required
@user_passes_test(is_admin)
def teacher_update(request, pk):
    teacher = get_object_or_404(Teacher, pk=pk)
    form = TeacherForm(request.POST or None, instance=teacher)
    if form.is_valid():
        form.save()
        messages.success(request, 'Teacher updated.')
        return redirect('teacher_list')
    return render(request, 'admin_portal/teacher_form.html', {'form': form, 'title': 'Edit Teacher'})


@login_required
@user_passes_test(is_admin)
def teacher_delete(request, pk):
    get_object_or_404(Teacher, pk=pk).delete()
    messages.success(request, 'Teacher deleted.')
    return redirect('teacher_list')


@login_required
@user_passes_test(is_admin)
def class_list(request):
    return render(request, 'admin_portal/class_list.html', {'classes': Class.objects.select_related('assigned_teacher')})


@login_required
@user_passes_test(is_admin)
def class_create(request):
    form = ClassForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, 'Class created.')
        return redirect('class_list')
    return render(request, 'admin_portal/class_form.html', {'form': form, 'title': 'Add Class'})


@login_required
@user_passes_test(is_admin)
def class_update(request, pk):
    class_obj = get_object_or_404(Class, pk=pk)
    form = ClassForm(request.POST or None, instance=class_obj)
    if form.is_valid():
        form.save()
        messages.success(request, 'Class updated.')
        return redirect('class_list')
    return render(request, 'admin_portal/class_form.html', {'form': form, 'title': 'Edit Class'})


@login_required
@user_passes_test(is_admin)
def class_delete(request, pk):
    get_object_or_404(Class, pk=pk).delete()
    messages.success(request, 'Class deleted.')
    return redirect('class_list')


@login_required
@user_passes_test(is_admin)
def schedule_list(request):
    schedules = Schedule.objects.select_related('class_name')
    return render(request, 'admin_portal/schedule_list.html', {'schedules': schedules})


@login_required
@user_passes_test(is_admin)
def schedule_create(request):
    form = ScheduleForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, 'Schedule created.')
        return redirect('schedule_list')
    return render(request, 'admin_portal/schedule_form.html', {'form': form, 'title': 'Add Schedule'})


@login_required
@user_passes_test(is_admin)
def schedule_update(request, pk):
    schedule = get_object_or_404(Schedule, pk=pk)
    form = ScheduleForm(request.POST or None, instance=schedule)
    if form.is_valid():
        form.save()
        messages.success(request, 'Schedule updated.')
        return redirect('schedule_list')
    return render(request, 'admin_portal/schedule_form.html', {'form': form, 'title': 'Edit Schedule'})


@login_required
@user_passes_test(is_admin)
def schedule_delete(request, pk):
    get_object_or_404(Schedule, pk=pk).delete()
    messages.success(request, 'Schedule deleted.')
    return redirect('schedule_list')


@login_required
@user_passes_test(is_admin)
def marks_list(request):
    return render(request, 'admin_portal/marks_list.html', {'marks_list': Marks.objects.select_related('student')})


@login_required
@user_passes_test(is_admin)
def marks_create(request):
    form = MarksForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, 'Marks saved.')
        return redirect('marks_list')
    return render(request, 'admin_portal/marks_form.html', {'form': form, 'title': 'Add Marks'})


@login_required
@user_passes_test(is_admin)
def marks_update(request, pk):
    marks = get_object_or_404(Marks, pk=pk)
    form = MarksForm(request.POST or None, instance=marks)
    if form.is_valid():
        form.save()
        messages.success(request, 'Marks updated.')
        return redirect('marks_list')
    return render(request, 'admin_portal/marks_form.html', {'form': form, 'title': 'Edit Marks'})


@login_required
@user_passes_test(is_admin)
def marks_delete(request, pk):
    get_object_or_404(Marks, pk=pk).delete()
    messages.success(request, 'Marks deleted.')
    return redirect('marks_list')


@login_required
@user_passes_test(is_admin)
def attendance_list(request):
    attendances = Attendance.objects.select_related('student')
    return render(request, 'admin_portal/attendance_list.html', {'attendances': attendances})


@login_required
@user_passes_test(is_admin)
def run_face_attendance(request):
    result = mark_attendance_with_camera(request)
    if result['status'] == 'success':
        messages.success(request, result['message'])
    else:
        messages.error(request, result['message'])
    return redirect('attendance_list')


@login_required
@user_passes_test(is_admin)
def fee_list(request):
    return render(request, 'admin_portal/fee_list.html', {'students': Student.objects.all()})


@login_required
@user_passes_test(is_admin)
def toggle_fee_status(request, pk):
    student = get_object_or_404(Student, pk=pk)
    student.fee_status = 'Paid' if student.fee_status == 'Unpaid' else 'Unpaid'
    student.save(update_fields=['fee_status'])
    messages.success(request, f'Fee status updated for {student.name}.')
    return redirect('fee_list')


@login_required
@user_passes_test(is_admin)
def announcement_list(request):
    return render(request, 'admin_portal/announcement_list.html', {'announcements': Announcement.objects.all()})


@login_required
@user_passes_test(is_admin)
def announcement_create(request):
    form = AnnouncementForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, 'Announcement posted.')
        return redirect('announcement_list')
    return render(request, 'admin_portal/announcement_form.html', {'form': form, 'title': 'New Announcement'})


@login_required
@user_passes_test(is_teacher)
def teacher_dashboard(request):
    teacher = Teacher.objects.filter(name=request.user.get_full_name()).first() or Teacher.objects.first()
    classes = Class.objects.filter(assigned_teacher=teacher) if teacher else Class.objects.none()
    return render(request, 'teacher_portal/dashboard.html', {'teacher': teacher, 'classes': classes})


@login_required
@user_passes_test(is_teacher)
def teacher_schedule_list(request):
    teacher = Teacher.objects.filter(name=request.user.get_full_name()).first() or Teacher.objects.first()
    schedules = Schedule.objects.filter(class_name__assigned_teacher=teacher).select_related('class_name') if teacher else []
    return render(request, 'teacher_portal/schedule_list.html', {'schedules': schedules})


@login_required
@user_passes_test(is_teacher)
def teacher_marks_list(request):
    teacher = Teacher.objects.filter(name=request.user.get_full_name()).first() or Teacher.objects.first()
    classes = Class.objects.filter(assigned_teacher=teacher)
    marks_list = Marks.objects.filter(student__class_name__in=classes)
    return render(request, 'teacher_portal/marks_list.html', {'marks_list': marks_list})


@login_required
@user_passes_test(is_teacher)
def teacher_marks_create(request):
    form = MarksForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, 'Marks entered successfully.')
        return redirect('teacher_marks_list')
    return render(request, 'teacher_portal/marks_form.html', {'form': form})


@login_required
@user_passes_test(is_teacher)
def teacher_attendance_view(request):
    teacher = Teacher.objects.filter(name=request.user.get_full_name()).first() or Teacher.objects.first()
    classes = Class.objects.filter(assigned_teacher=teacher)
    attendances = Attendance.objects.filter(student__class_name__in=classes).select_related('student')
    return render(request, 'teacher_portal/attendance_list.html', {'attendances': attendances})


@login_required
@user_passes_test(is_teacher)
def generate_report_card_pdf(request, student_id):
    student = get_object_or_404(Student, pk=student_id)
    student_marks = student.marks.all()
    average_marks = student_marks.aggregate(avg=Avg('marks'))['avg'] or 0

    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4)
    pdf.setFont('Helvetica-Bold', 16)
    pdf.drawString(50, 800, 'Digital Report Card')
    pdf.setFont('Helvetica', 12)
    pdf.drawString(50, 770, f'Student: {student.name}')
    pdf.drawString(50, 750, f'Roll No: {student.roll_no}')
    pdf.drawString(50, 730, f'Class: {student.class_name.name}')
    pdf.drawString(50, 710, f'Attendance: {student.attendance_percentage}%')
    pdf.drawString(50, 690, f'Average Marks: {round(average_marks, 2)}')

    y_pos = 660
    for mark in student_marks:
        pdf.drawString(60, y_pos, f'{mark.subject} - {mark.exam_type}: {mark.marks}')
        y_pos -= 20

    pdf.showPage()
    pdf.save()
    buffer.seek(0)
    return FileResponse(buffer, as_attachment=True, filename=f'{student.roll_no}_report_card.pdf')


@login_required
@user_passes_test(is_student)
def student_dashboard(request):
    student = Student.objects.filter(name=request.user.get_full_name()).first() or Student.objects.first()
    prediction = Prediction.objects.filter(student=student).first() if student else None
    announcements = Announcement.objects.all()[:5]
    return render(request, 'student_portal/dashboard.html', {'student': student, 'prediction': prediction, 'announcements': announcements})


@login_required
@user_passes_test(is_student)
def student_profile(request):
    student = Student.objects.filter(name=request.user.get_full_name()).first() or Student.objects.first()
    return render(request, 'student_portal/profile.html', {'student': student})


@login_required
@user_passes_test(is_student)
def student_prediction(request):
    student = Student.objects.filter(name=request.user.get_full_name()).first() or Student.objects.first()
    prediction = Prediction.objects.filter(student=student).first() if student else None
    if request.method == 'POST' and student:
        generated = generate_student_prediction(student)
        if generated:
            messages.success(request, 'Prediction generated.')
            return redirect('student_prediction')
        messages.error(request, 'Not enough marks data to generate prediction.')
    return render(request, 'student_portal/prediction.html', {'student': student, 'prediction': prediction})
