from django.urls import path
from . import views

urlpatterns = [
    path('', views.course_list, name='course_list'),
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),
    path('teacher/dashboard/', views.teacher_dashboard, name='teacher_dashboard'),
    path('teacher/course/create/', views.course_create, name='course_create'),
    path('teacher/course/<int:pk>/edit/', views.course_edit, name='course_edit'),
    path('teacher/course/<int:pk>/delete/', views.course_delete, name='course_delete'),
    path('teacher/course/<int:course_id>/lesson/create/', views.lesson_create, name='lesson_create'),
    path('student/dashboard/', views.student_dashboard, name='student_dashboard'),
    path('course/<int:course_id>/',views.course_detail,name='course_detail'),
    path('course/<int:course_id>/enroll/',views.enroll_course,name='enroll_course'),
]

# CRUD Create Read Update Delete