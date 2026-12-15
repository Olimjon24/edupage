from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib import messages
from django.contrib.auth.models import Group
from django.contrib.auth.decorators import user_passes_test, login_required
from django.views.decorators.http import require_POST

from .forms import RegisterForm, CourseForm, LessonForm
from .models import Course, Lesson, Enrollment, Teacher


def home(request):
    return render(request, 'home.html')


def about(request):
    return render(request, 'about.html')


def course_list(request):
    courses = Course.objects.all().order_by('-created_at')
    return render(request, 'course_list.html', {'courses': courses})


def register_view(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            student_group, created = Group.objects.get_or_create(name='Student')
            user.groups.add(student_group)
            login(request, user)
            return redirect('home')
    else:
        form = RegisterForm()

    return render(request, 'register.html', {'form': form})


def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            if user.is_superuser or user.is_staff or user.groups.filter(name='Teacher').exists():
                return redirect('teacher_dashboard')
            return redirect('home')

        messages.error(request, "Login yoki parol noto'g'ri")

    return render(request, 'login.html')


def logout_view(request):
    if request.method == 'POST':
        logout(request)
    return redirect('home')


def is_teacher(user):
    return (
        user.is_authenticated
        and (
            user.is_staff
            or user.is_superuser
            or user.groups.filter(name='Teacher').exists()
            or user.courses.exists()
        )
    )


teacher_required = user_passes_test(is_teacher, login_url='login')


@teacher_required
def teacher_dashboard(request):
    if request.user.is_staff or request.user.is_superuser:
        courses = Course.objects.all().order_by('-created_at')
    else:
        courses = Course.objects.filter(teacher=request.user).order_by('-created_at')

    return render(request, 'teacher_dashboard.html', {'courses': courses})


@teacher_required
def course_create(request):
    if request.method == 'POST':
        form = CourseForm(request.POST)
        if form.is_valid():
            course = form.save(commit=False)
            course.teacher = request.user
            course.save()
            return redirect('teacher_dashboard')
    else:
        form = CourseForm()

    return render(request, 'course_form.html', {'form': form})


@teacher_required
def course_edit(request, pk):
    course = get_object_or_404(Course, pk=pk)
    if not (request.user.is_staff or request.user.is_superuser) and course.teacher_id != request.user.id:
        from django.core.exceptions import PermissionDenied
        raise PermissionDenied

    if request.method == 'POST':
        form = CourseForm(request.POST, instance=course)
        if form.is_valid():
            form.save()
            return redirect('teacher_dashboard')
    else:
        form = CourseForm(instance=course)

    return render(request, 'course_form.html', {'form': form})


@teacher_required
def course_delete(request, pk):
    course = get_object_or_404(Course, pk=pk)
    if not (request.user.is_staff or request.user.is_superuser) and course.teacher_id != request.user.id:
        from django.core.exceptions import PermissionDenied
        raise PermissionDenied

    if request.method == 'POST':
        course.delete()
        return redirect('teacher_dashboard')

    return render(request, 'course_confirm_delete.html', {'course': course})


@teacher_required
def lesson_create(request, course_id):
    course = get_object_or_404(Course, pk=course_id)
    if not (request.user.is_staff or request.user.is_superuser) and course.teacher_id != request.user.id:
        from django.core.exceptions import PermissionDenied
        raise PermissionDenied

    if request.method == 'POST':
        form = LessonForm(request.POST)
        if form.is_valid():
            lesson = form.save(commit=False)
            lesson.course = course
            lesson.save()
            return redirect('teacher_dashboard')
    else:
        form = LessonForm()

    return render(request, 'lesson_form.html', {'form': form, 'course': course})


@login_required
def student_dashboard(request):

    if Teacher.objects.filter(user=request.user).exists():
        return redirect('teacher_dashboard')

    enrollments = Enrollment.objects.filter(
        student=request.user
    ).select_related('course')

    context = {
        'enrollments': enrollments
    }

    return render(
        request,
        'student/dashboard.html',
        context
    )

@login_required
@require_POST
def enroll_course(request, course_id):

    course = get_object_or_404(Course, id=course_id)

    # Teacher student sifatida yozilmasin
    if Teacher.objects.filter(user=request.user).exists():
        messages.error(request, "Teacher kursga yozila olmaydi.")
        return redirect('course_detail', course_id=course.id)

    enrollment, created = Enrollment.objects.get_or_create(
        student=request.user,
        course=course
    )

    if created:
        messages.success(
            request,
            "Siz kursga muvaffaqiyatli yozildingiz!"
        )
    else:
        messages.info(
            request,
            "Siz bu kursga avval yozilgansiz."
        )

    return redirect('course_detail', course_id=course.id)


@login_required
def course_detail(request, course_id):

    course = get_object_or_404(Course, id=course_id)

    is_teacher = Teacher.objects.filter(
        user=request.user
    ).exists()

    is_enrolled = Enrollment.objects.filter(
        student=request.user,
        course=course
    ).exists()

    lessons = []

    if is_enrolled or is_teacher:
        lessons = Lesson.objects.filter(course=course)

    context = {
        'course': course,
        'is_enrolled': is_enrolled,
        'is_teacher': is_teacher,
        'lessons': lessons,
    }

    return render(
        request,
        'courses/course_detail.html',
        context
    )
