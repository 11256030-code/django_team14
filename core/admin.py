from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Teacher, Student, Course, Enrollment, Comment

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'name', 'role', 'is_staff')
    fieldsets = UserAdmin.fieldsets + (
        (None, {'fields': ('role', 'name', 'avatar')}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        (None, {'fields': ('role', 'name', 'avatar')}),
    )

@admin.register(Teacher)
class TeacherAdmin(admin.ModelAdmin):
    list_display = ('user', 'get_name')
    def get_name(self, obj):
        return obj.user.name
    get_name.short_description = 'Name'

@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('student_no', 'get_name', 'user')
    def get_name(self, obj):
        return obj.user.name
    get_name.short_description = 'Name'

@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('course_code', 'name', 'teacher', 'semester', 'year')
    search_fields = ('course_code', 'name')

@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ('student', 'course', 'total_score')
    list_filter = ('course',)

@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ('user', 'course', 'created_at')
