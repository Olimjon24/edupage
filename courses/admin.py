from django.contrib import admin
from .models import Course, Category, Teacher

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


admin.site.register(Teacher)