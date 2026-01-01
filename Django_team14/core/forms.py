from django import forms
from .models import Comment

class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ['content']
        widgets = {
            'content': forms.Textarea(attrs={'rows': 3, 'placeholder': '對此課程發表評論...'}),
        }

from django.contrib.auth.forms import UserCreationForm
from .models import User, Student, Teacher
from django.db import transaction

class StudentRegistrationForm(UserCreationForm):
    name = forms.CharField(max_length=100, label='姓名', required=True)
    student_no = forms.CharField(max_length=20, label='學號', required=True)

    class Meta(UserCreationForm.Meta):
        model = User
        fields = UserCreationForm.Meta.fields + ('name',)

    def clean_student_no(self):
        student_no = self.cleaned_data.get('student_no')
        if Student.objects.filter(student_no=student_no).exists():
            raise forms.ValidationError('此學號已被註冊，請使用其他學號。')
        return student_no

    @transaction.atomic
    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = 'student'
        user.name = self.cleaned_data['name']
        if commit:
            user.save()
            Student.objects.create(user=user, student_no=self.cleaned_data['student_no'])
        return user

class TeacherRegistrationForm(UserCreationForm):
    name = forms.CharField(max_length=100, label='姓名', required=True)

    class Meta(UserCreationForm.Meta):
        model = User
        fields = UserCreationForm.Meta.fields + ('name',)

    @transaction.atomic
    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = 'teacher'
        user.name = self.cleaned_data['name']
        if commit:
            user.save()
            Teacher.objects.create(user=user)
        return user

from .models import Course

class ProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['name', 'avatar']
        labels = {
            'name': '姓名',
            'avatar': '個人頭像',
        }

class CourseForm(forms.ModelForm):
    class Meta:
        model = Course
        fields = ['name', 'course_code', 'semester', 'year']
        labels = {
            'name': '課程名稱',
            'course_code': '課程代碼',
            'semester': '學期',
            'year': '學年',
        }
class AdminCourseForm(forms.ModelForm):
    """Form for admin to create/edit courses and assign teachers"""
    teacher = forms.ModelChoiceField(
        queryset=Teacher.objects.all().select_related('user'),
        label='授課教師',
        required=True
    )
    
    class Meta:
        model = Course
        fields = ['name', 'course_code', 'semester', 'year', 'teacher']
        labels = {
            'name': '課程名稱',
            'course_code': '課程代碼',
            'semester': '學期',
            'year': '學年',
            'teacher': '授課教師',
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Customize teacher field display
        self.fields['teacher'].queryset = Teacher.objects.all().select_related('user')
        self.fields['teacher'].label_from_instance = lambda obj: f"{obj.user.name} ({obj.user.username})"