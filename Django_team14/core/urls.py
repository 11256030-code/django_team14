from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('login/', views.CustomLoginView.as_view(), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='login'), name='logout'),
    
    # Teacher URLs
    path('teacher/', views.teacher_dashboard, name='teacher_dashboard'),
    path('teacher/course/<int:pk>/', views.teacher_course_detail, name='teacher_course_detail'),
    path('teacher/add-course/', views.add_course, name='add_course'),
    
    # Student URLs
    path('student/', views.student_dashboard, name='student_dashboard'),
    path('student/catalog/', views.course_catalog, name='course_catalog'),
    path('student/enroll/<int:pk>/', views.enroll_course, name='enroll_course'),
    path('student/drop/<int:pk>/', views.drop_course, name='drop_course'),
    path('student/course/<int:pk>/', views.student_course_detail, name='student_course_detail'),
    
    # Registration URLs
    path('register/student/', views.register_student, name='register_student'),
    path('register/teacher/', views.register_teacher, name='register_teacher'),
    
    # Profile URLs
    path('profile/edit/', views.edit_profile, name='edit_profile'),
    
    # Comment URLs
    path('comment/edit/<int:pk>/', views.edit_comment, name='edit_comment'),
    path('comment/delete/<int:pk>/', views.delete_comment, name='delete_comment'),
    
    # Admin URLs
    path('system/dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('system/teachers/', views.admin_teachers, name='admin_teachers'),
    path('system/teachers/add/', views.admin_add_teacher, name='admin_add_teacher'),
    path('system/students/', views.admin_students, name='admin_students'),
    path('system/courses/', views.admin_courses, name='admin_courses'),
    path('system/courses/add/', views.admin_add_course, name='admin_add_course'),
    path('system/courses/<int:pk>/edit/', views.admin_edit_course, name='admin_edit_course'),
    path('system/courses/<int:pk>/delete/', views.admin_delete_course, name='admin_delete_course'),]