
from django.contrib import admin
from .models import Course, Category, Teacher, Enrollment


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'title',
        'price',
        'category',
        'teacher',
        'created_at'
    )

    search_fields = ('title',)
    list_filter = ('category',)


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'student',
        'course',
        'enrolled_at'
    )

    search_fields = (
        'student__username',
        'course__title',
    )

    list_filter = ('course', 'enrolled_at')


admin.site.register(Teacher)
