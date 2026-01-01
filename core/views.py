from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.views import LoginView
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden

class CustomLoginView(LoginView):
    template_name = 'registration/login.html'
    redirect_authenticated_user = True

    def get_success_url(self):
        user = self.request.user
        if user.role == 'teacher':
            return '/teacher/'
        elif user.role == 'student':
            return '/student/'
        elif user.role == 'admin':
            return '/system/dashboard/'
        return '/'

def index(request):
    if request.user.is_authenticated:
        if request.user.role == 'teacher':
            return redirect('teacher_dashboard')
        elif request.user.role == 'student':
            return redirect('student_dashboard')
        elif request.user.role == 'admin':
            return redirect('admin_dashboard')
    return render(request, 'index.html')

from .models import Course, Enrollment, Comment, Student, Teacher

@login_required
def teacher_dashboard(request):
    courses = Course.objects.filter(teacher__user=request.user)
    return render(request, 'teacher/dashboard.html', {'courses': courses})

@login_required
def teacher_course_detail(request, pk):
    course = Course.objects.get(pk=pk, teacher__user=request.user)
    comments = Comment.objects.filter(course=course).order_by('-created_at')
    
    if request.method == 'POST':
        # Handle comment posting
        if 'post_comment' in request.POST:
            form = CommentForm(request.POST)
            if form.is_valid():
                comment = form.save(commit=False)
                comment.course = course
                comment.user = request.user
                comment.save()
                return redirect('teacher_course_detail', pk=pk)
        # Handle grade updates
        elif 'save_grades' in request.POST:
            for key, value in request.POST.items():
                if key.startswith('midterm_'):
                    enrollment_id = key.split('_')[1]
                    enrollment = Enrollment.objects.get(id=enrollment_id, course=course)
                    enrollment.midterm_score = float(value) if value else None
                    enrollment.save()
                elif key.startswith('final_'):
                    enrollment_id = key.split('_')[1]
                    enrollment = Enrollment.objects.get(id=enrollment_id, course=course)
                    enrollment.final_score = float(value) if value else None
                    enrollment.save()
            
            return redirect('teacher_course_detail', pk=pk)
    
    comment_form = CommentForm()
    enrollments = course.enrollments.all().select_related('student__user')
    return render(request, 'teacher/course_detail.html', {
        'course': course, 
        'enrollments': enrollments,
        'comments': comments,
        'comment_form': comment_form
    })


from .forms import CommentForm

@login_required
def student_dashboard(request):
    # Check if student
    if not hasattr(request.user, 'student_profile'):
         # Fallback or redirect
         pass 

    student = request.user.student_profile
    enrollments = Enrollment.objects.filter(student=student).select_related('course', 'course__teacher__user')
    
    # Calculate Average
    total_scores = [e.total_score for e in enrollments if e.total_score is not None]
    average_score = sum(total_scores) / len(total_scores) if total_scores else None

    return render(request, 'student/dashboard.html', {'enrollments': enrollments, 'average_score': average_score})

@login_required
def student_course_detail(request, pk):
    enrollment = Enrollment.objects.get(pk=pk, student__user=request.user)
    course = enrollment.course
    comments = Comment.objects.filter(course=course).order_by('-created_at')

    if request.method == 'POST':
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.course = course
            comment.user = request.user
            comment.save()
            return redirect('student_course_detail', pk=pk)
    else:
        form = CommentForm()

    return render(request, 'student/course_detail.html', {
        'enrollment': enrollment,
        'course': course,
        'comments': comments,
        'form': form
    })


from .forms import StudentRegistrationForm, TeacherRegistrationForm
from django.contrib.auth import login

def register_student(request):
    if request.method == 'POST':
        form = StudentRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('student_dashboard')
    else:
        form = StudentRegistrationForm()
    return render(request, 'registration/register_student.html', {'form': form})

def register_teacher(request):
    if request.method == 'POST':
        form = TeacherRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('teacher_dashboard')
    else:
        form = TeacherRegistrationForm()
    return render(request, 'registration/register_teacher.html', {'form': form})

from .forms import ProfileForm, CourseForm, AdminCourseForm

@login_required
def edit_profile(request):
    if request.method == 'POST':
        form = ProfileForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            # Redirect based on role
            if request.user.role == 'teacher':
                return redirect('teacher_dashboard')
            else:
                return redirect('student_dashboard')
    else:
        form = ProfileForm(instance=request.user)
    return render(request, 'profile/edit.html', {'form': form})

@login_required
def add_course(request):
    if request.user.role != 'teacher':
        return redirect('index')
    
    if request.method == 'POST':
        form = CourseForm(request.POST)
        if form.is_valid():
            course = form.save(commit=False)
            course.teacher = request.user.teacher_profile
            course.save()
            return redirect('teacher_dashboard')
    else:
        form = CourseForm()
    return render(request, 'teacher/add_course.html', {'form': form})

from django.db.models import Exists, OuterRef

@login_required
def course_catalog(request):
    if request.user.role != 'student':
        return redirect('index')
    
    # Get courses and annotate with enrollment status
    student = request.user.student_profile
    enrolled_courses = Enrollment.objects.filter(
        student=student,
        course=OuterRef('pk')
    )
    courses = Course.objects.annotate(
        is_enrolled=Exists(enrolled_courses)
    ).all()
    
    return render(request, 'student/catalog.html', {'courses': courses})

@login_required
def enroll_course(request, pk):
    if request.user.role != 'student':
        return redirect('index')
    
    course = get_object_or_404(Course, pk=pk)
    student = request.user.student_profile
    
    # Check if already enrolled
    if not Enrollment.objects.filter(student=student, course=course).exists():
        Enrollment.objects.create(student=student, course=course)
        
    return redirect('student_dashboard')

@login_required
def drop_course(request, pk):
    if request.user.role != 'student':
        return redirect('index')
    
    course = get_object_or_404(Course, pk=pk)
    student = request.user.student_profile
    
    # Delete enrollment
    Enrollment.objects.filter(student=student, course=course).delete()
    
    return redirect('student_dashboard')

@login_required
def edit_comment(request, pk):
    comment = get_object_or_404(Comment, pk=pk)
    if comment.user != request.user:
        return redirect('index') # Permissions
    
    if request.method == 'POST':
        form = CommentForm(request.POST, instance=comment)
        if form.is_valid():
            form.save()
            # Redirect back to course detail
            if request.user.role == 'teacher':
                return redirect('teacher_course_detail', pk=comment.course.pk)
            else:
                return redirect('student_course_detail', pk=comment.course.pk)
    else:
        form = CommentForm(instance=comment)
    return render(request, 'comment/edit.html', {'form': form})

@login_required
def delete_comment(request, pk):
    comment = get_object_or_404(Comment, pk=pk)
    if comment.user != request.user:
        return redirect('index')
    
    course_pk = comment.course.pk
    role = request.user.role
    comment.delete()
    
    if role == 'teacher':
        return redirect('teacher_course_detail', pk=course_pk)
    else:
        return redirect('student_course_detail', pk=course_pk)


# ==================== Admin Functions ====================

def check_admin(user):
    """Check if user is admin"""
    return user.is_authenticated and user.role == 'admin'

@login_required
def admin_dashboard(request):
    """Admin dashboard - overview of system"""
    if request.user.role != 'admin':
        return HttpResponseForbidden('只有管理員可以存取此頁面')
    
    teachers_count = Teacher.objects.count()
    students_count = Student.objects.count()
    courses_count = Course.objects.count()
    enrollments_count = Enrollment.objects.count()
    
    context = {
        'teachers_count': teachers_count,
        'students_count': students_count,
        'courses_count': courses_count,
        'enrollments_count': enrollments_count,
    }
    return render(request, 'admin/dashboard.html', context)

@login_required
def admin_teachers(request):
    """Manage teachers"""
    if request.user.role != 'admin':
        return HttpResponseForbidden('只有管理員可以存取此頁面')
    
    teachers = Teacher.objects.all().select_related('user')
    return render(request, 'admin/teachers.html', {'teachers': teachers})

@login_required
def admin_add_teacher(request):
    """Add new teacher"""
    if request.user.role != 'admin':
        return HttpResponseForbidden('只有管理員可以存取此頁面')
    
    if request.method == 'POST':
        form = TeacherRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            return redirect('admin_teachers')
    else:
        form = TeacherRegistrationForm()
    
    return render(request, 'admin/add_teacher.html', {'form': form})

@login_required
def admin_students(request):
    """View all students"""
    if request.user.role != 'admin':
        return HttpResponseForbidden('只有管理員可以存取此頁面')
    
    students = Student.objects.all().select_related('user')
    return render(request, 'admin/students.html', {'students': students})

@login_required
def admin_courses(request):
    """Manage courses"""
    if request.user.role != 'admin':
        return HttpResponseForbidden('只有管理員可以存取此頁面')
    
    courses = Course.objects.all().select_related('teacher__user')
    return render(request, 'admin/courses.html', {'courses': courses})

@login_required
def admin_add_course(request):
    """Add course and assign teacher"""
    if request.user.role != 'admin':
        return HttpResponseForbidden('只有管理員可以存取此頁面')
    
    if request.method == 'POST':
        form = AdminCourseForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('admin_courses')
    else:
        form = AdminCourseForm()
    
    return render(request, 'admin/add_course.html', {'form': form})

@login_required
def admin_edit_course(request, pk):
    """Edit course and teacher assignment"""
    if request.user.role != 'admin':
        return HttpResponseForbidden('只有管理員可以存取此頁面')
    
    course = get_object_or_404(Course, pk=pk)
    
    if request.method == 'POST':
        form = AdminCourseForm(request.POST, instance=course)
        if form.is_valid():
            form.save()
            return redirect('admin_courses')
    else:
        form = AdminCourseForm(instance=course)
    
    return render(request, 'admin/edit_course.html', {'form': form, 'course': course})

@login_required
def admin_delete_course(request, pk):
    """Delete a course"""
    if request.user.role != 'admin':
        return HttpResponseForbidden('只有管理員可以存取此頁面')
    
    course = get_object_or_404(Course, pk=pk)
    
    if request.method == 'POST':
        course.delete()
        return redirect('admin_courses')
    
    return render(request, 'admin/delete_course.html', {'course': course})
