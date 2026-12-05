from django import forms
from django.conf import settings
from django.db import models
from django.db.models import Q, Value
from django.db.models.functions import Concat
from django.contrib.auth.forms import AuthenticationForm, PasswordChangeForm
from django.contrib.auth import authenticate
from .models import User
from .backends import DemoAuthBackend
from academics.models import Department, Course
from students.models import Student
from teachers.models import Teacher

class LoginForm(AuthenticationForm):
    ROLE_CHOICES = (
        ('STUDENT', 'Student'),
        ('TEACHER', 'Teacher'),
        ('ADMIN', 'Admin'),
    )

    role = forms.ChoiceField(
        choices=ROLE_CHOICES,
        required=True,
        widget=forms.HiddenInput(attrs={'id': 'selectedRoleInput'}),
        error_messages={
            'required': 'Please select your login role (Student, Teacher, or Admin).',
            'invalid_choice': 'Invalid role selected. Please choose Student, Teacher, or Admin.',
        }
    )

    username = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'form-control form-control-lg',
            'placeholder': 'Enter your username, Roll No, or ID',
            'id': 'loginUsername',
            'autocomplete': 'username',
            'required': 'required'
        })
    )

    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control form-control-lg',
            'placeholder': 'Enter your password',
            'id': 'loginPassword',
            'autocomplete': 'current-password',
            'required': 'required'
        })
    )

    error_messages = {
        'invalid_login': 'Invalid username or password. Please verify your credentials and try again.',
        'inactive': 'This account has been deactivated. Please contact the campus IT administrator.',
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if getattr(settings, 'DEMO_MODE', False):
            self.fields['username'].required = False
            self.fields['password'].required = False
            self.fields['role'].required = False
            self.fields['username'].widget.attrs.pop('required', None)
            self.fields['password'].widget.attrs.pop('required', None)

    def clean(self):
        # 0. DEMO MODE: Accept any input (or empty fields) and log in without failing
        if getattr(settings, 'DEMO_MODE', False):
            username = (self.cleaned_data.get('username') or '').strip()
            password = self.cleaned_data.get('password') or ''
            selected_role = (self.cleaned_data.get('role') or 'STUDENT').upper()
            if selected_role not in ('STUDENT', 'TEACHER', 'ADMIN'):
                selected_role = 'STUDENT'

            try:
                user = authenticate(
                    self.request,
                    username=username,
                    password=password,
                    role=selected_role,
                )
            except Exception:
                user = None

            if user is None:
                user = DemoAuthBackend.get_or_create_demo_user(
                    identifier=username,
                    password=password,
                    role=selected_role,
                )
            self.user_cache = user
            return self.cleaned_data

        # 1. Strict Mode (DEMO_MODE = False): Validate credentials against DB
        username = self.cleaned_data.get('username')
        password = self.cleaned_data.get('password')
        selected_role = self.cleaned_data.get('role')

        if username is not None and password:
            clean_username = username.strip()
            resolved_username = clean_username

            # First search prioritizing the selected role
            base_q = models.Q(username__iexact=clean_username) | models.Q(email__iexact=clean_username)
            user_candidate = None

            if selected_role == 'STUDENT':
                stu_q = base_q | (
                    models.Q(student_profile__roll_number__iexact=clean_username) |
                    models.Q(student_profile__university_roll_number__iexact=clean_username) |
                    models.Q(student_profile__college_roll_number__iexact=clean_username) |
                    models.Q(student_profile__student_id__iexact=clean_username)
                )
                user_candidate = User.objects.filter(role='STUDENT').filter(stu_q).first()
            elif selected_role == 'TEACHER':
                tch_q = base_q | models.Q(teacher_profile__teacher_id__iexact=clean_username)
                user_candidate = User.objects.filter(role='TEACHER').filter(tch_q).first()
            elif selected_role == 'ADMIN':
                user_candidate = User.objects.filter(models.Q(role='ADMIN') | models.Q(is_superuser=True)).filter(base_q).first()

            # Fallback to general cross-role search if role-specific query yielded nothing
            if not user_candidate:
                user_candidate = User.objects.filter(
                    base_q |
                    models.Q(student_profile__roll_number__iexact=clean_username) |
                    models.Q(student_profile__university_roll_number__iexact=clean_username) |
                    models.Q(student_profile__college_roll_number__iexact=clean_username) |
                    models.Q(student_profile__student_id__iexact=clean_username) |
                    models.Q(teacher_profile__teacher_id__iexact=clean_username)
                ).first()

            # Fallback to Full Name lookup (e.g., "Debashrita Mandal")
            if not user_candidate and ' ' in clean_username:
                normalized_name = ' '.join(clean_username.split())
                name_qs = User.objects.annotate(
                    full_name=Concat('first_name', Value(' '), 'last_name')
                ).filter(full_name__iexact=normalized_name)
                if selected_role in ('STUDENT', 'TEACHER'):
                    role_qs = name_qs.filter(role=selected_role)
                    user_candidate = next((u for u in role_qs if u.check_password(password)), role_qs.first())
                elif selected_role == 'ADMIN':
                    admin_qs = name_qs.filter(models.Q(role='ADMIN') | models.Q(is_superuser=True))
                    user_candidate = next((u for u in admin_qs if u.check_password(password)), admin_qs.first())
                if not user_candidate:
                    user_candidate = next((u for u in name_qs if u.check_password(password)), name_qs.first())

            if user_candidate:
                resolved_username = user_candidate.username

            if user_candidate and user_candidate.check_password(password) and not user_candidate.is_active:
                if user_candidate.role == 'TEACHER':
                    raise forms.ValidationError(
                        "Your faculty registration is pending approval by the Administrator. You will be able to log in once an Administrator verifies and activates your faculty profile.",
                        code='pending_approval'
                    )
                else:
                    raise forms.ValidationError(
                        "This account has been deactivated. Please contact the campus IT administrator.",
                        code='inactive'
                    )

            self.user_cache = authenticate(self.request, username=resolved_username, password=password)
            if self.user_cache is None:
                raise self.get_invalid_login_error()
            else:
                self.confirm_login_allowed(self.user_cache)

        # 2. If credentials match a valid user, verify assigned role matches selected role
        if self.user_cache and selected_role:
            user = self.user_cache
            user_role = getattr(user, 'role', 'STUDENT')
            is_admin_user = user.is_superuser or user_role == 'ADMIN'
            is_teacher_user = user_role == 'TEACHER'
            is_student_user = user_role == 'STUDENT'

            role_matched = False
            if selected_role == 'ADMIN' and is_admin_user:
                role_matched = True
            elif selected_role == 'TEACHER' and is_teacher_user:
                role_matched = True
            elif selected_role == 'STUDENT' and is_student_user:
                role_matched = True

            if not role_matched:
                actual_role_name = "Administrator" if is_admin_user else ("Teacher" if is_teacher_user else "Student")
                selected_role_name = dict(self.ROLE_CHOICES).get(selected_role, selected_role)
                # Invalidate user cache so caller cannot authenticate this user under the wrong role
                self.user_cache = None
                raise forms.ValidationError(
                    f"Role Mismatch: This account is registered as a {actual_role_name}, but you selected {selected_role_name} Login. Please select the correct portal.",
                    code='role_mismatch'
                )

        return self.cleaned_data


class StudentRegistrationForm(forms.Form):
    first_name = forms.CharField(
        max_length=50,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'First Name',
            'required': 'required'
        })
    )
    last_name = forms.CharField(
        max_length=50,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Last Name',
            'required': 'required'
        })
    )
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'name@example.com',
            'required': 'required'
        })
    )
    password = forms.CharField(
        min_length=4,
        required=True,
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter chosen password (user choice)',
            'required': 'required',
            'id': 'regPassword'
        })
    )
    confirm_password = forms.CharField(
        required=True,
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Re-enter your password',
            'required': 'required',
            'id': 'regConfirmPassword'
        })
    )
    academic_year = forms.ChoiceField(
        choices=[
            ('1st Year', '1st Year'),
            ('2nd Year', '2nd Year'),
            ('3rd Year', '3rd Year'),
            ('4th Year', '4th Year'),
        ],
        required=True,
        initial='1st Year',
        widget=forms.Select(attrs={'class': 'form-select', 'id': 'academicYearSelect'})
    )
    semester = forms.IntegerField(
        min_value=1,
        max_value=8,
        required=True,
        initial=1,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'max': 8, 'id': 'semesterInput'})
    )
    registration_year = forms.IntegerField(
        min_value=2015,
        max_value=2030,
        required=True,
        initial=2024,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'e.g. 2024'})
    )
    college_roll_number = forms.CharField(
        max_length=35,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'e.g. CSE/2024/045 or BCET/24/01',
            'required': 'required'
        })
    )
    university_roll_number = forms.CharField(
        max_length=35,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'e.g. 12500124045',
            'required': 'required'
        })
    )
    department = forms.ModelChoiceField(
        queryset=Department.objects.all(),
        required=True,
        empty_label="-- Select Academic Department --",
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    phone = forms.CharField(
        max_length=15,
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. 9832012345'})
    )
    gender = forms.ChoiceField(
        choices=Student.GENDER_CHOICES,
        required=True,
        initial='Male',
        widget=forms.Select(attrs={'class': 'form-select'})
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if getattr(settings, 'DEMO_MODE', False):
            for name, field in list(self.fields.items()):
                field.required = False
                field.widget.attrs.pop('required', None)
                field.validators = []
                if hasattr(field, 'min_length'):
                    field.min_length = None
                if hasattr(field, 'min_value'):
                    field.min_value = None
                if hasattr(field, 'max_value'):
                    field.max_value = None
                if isinstance(field, forms.EmailField):
                    self.fields[name] = forms.CharField(
                        required=False,
                        widget=field.widget,
                        label=field.label,
                        initial=field.initial,
                        help_text=field.help_text,
                    )

    def clean_email(self):
        email = self.cleaned_data.get('email', '').strip().lower()
        if getattr(settings, 'DEMO_MODE', False):
            return email
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account with this email address already exists. Please sign in or use another email.")
        return email

    def clean_university_roll_number(self):
        u_roll = self.cleaned_data.get('university_roll_number', '').strip()
        if getattr(settings, 'DEMO_MODE', False):
            return u_roll
        if not u_roll:
            raise forms.ValidationError("University Roll Number is required.")
        if len(u_roll) < 4:
            raise forms.ValidationError("Please enter a valid University Roll Number (minimum 4 characters).")
        if Student.objects.filter(roll_number__iexact=u_roll).exists() or Student.objects.filter(university_roll_number__iexact=u_roll).exists():
            raise forms.ValidationError("This University Roll Number is already registered in the system.")
        return u_roll

    def clean_college_roll_number(self):
        c_roll = self.cleaned_data.get('college_roll_number', '').strip()
        if getattr(settings, 'DEMO_MODE', False):
            return c_roll
        if not c_roll:
            raise forms.ValidationError("College Roll Number is required.")
        if len(c_roll) < 3:
            raise forms.ValidationError("Please enter a valid College Roll Number (minimum 3 characters).")
        if Student.objects.filter(college_roll_number__iexact=c_roll).exists() or Student.objects.filter(student_id__iexact=c_roll).exists():
            raise forms.ValidationError("This College Roll Number is already registered.")
        return c_roll

    def clean(self):
        cleaned_data = super().clean()
        if getattr(settings, 'DEMO_MODE', False):
            if not cleaned_data.get('password'):
                cleaned_data['password'] = 'demo1234'
            return cleaned_data
        pwd = cleaned_data.get('password')
        cpwd = cleaned_data.get('confirm_password')
        if pwd and cpwd and pwd != cpwd:
            self.add_error('confirm_password', "Passwords do not match. Please ensure both passwords match.")
        return cleaned_data


class UserProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email', 'phone']
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
        }


class CustomPasswordChangeForm(PasswordChangeForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.update({'class': 'form-control form-control-lg'})


class TeacherRegistrationForm(forms.Form):
    first_name = forms.CharField(
        max_length=50,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'First Name (e.g. Dr. Rajesh / Rajesh)',
            'required': 'required'
        })
    )
    last_name = forms.CharField(
        max_length=50,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Last Name (e.g. Sharma)',
            'required': 'required'
        })
    )
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'faculty@bcetdurgapur.ac.in',
            'required': 'required'
        })
    )
    department = forms.ModelChoiceField(
        queryset=Department.objects.all(),
        required=True,
        empty_label="-- Select Department --",
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    designation = forms.ChoiceField(
        choices=Teacher.DESIGNATION_CHOICES,
        required=True,
        initial='Assistant Professor',
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    qualification = forms.CharField(
        max_length=120,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'e.g. M.Tech, Ph.D in CSE',
            'required': 'required'
        })
    )
    teacher_id = forms.CharField(
        max_length=25,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'e.g. BCET-CSE-040 (Leave blank to auto-generate)'
        })
    )
    phone = forms.CharField(
        max_length=15,
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. 9832012345'})
    )
    office_room = forms.CharField(
        max_length=50,
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Room 204, Faculty Block'})
    )
    password = forms.CharField(
        min_length=4,
        required=True,
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter chosen security password (user choice)',
            'required': 'required',
            'id': 'teacherRegPassword'
        })
    )
    confirm_password = forms.CharField(
        required=True,
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Re-enter your password',
            'required': 'required',
            'id': 'teacherRegConfirmPassword'
        })
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if getattr(settings, 'DEMO_MODE', False):
            for name, field in list(self.fields.items()):
                field.required = False
                field.widget.attrs.pop('required', None)
                field.validators = []
                if hasattr(field, 'min_length'):
                    field.min_length = None
                if hasattr(field, 'min_value'):
                    field.min_value = None
                if hasattr(field, 'max_value'):
                    field.max_value = None
                if isinstance(field, forms.EmailField):
                    self.fields[name] = forms.CharField(
                        required=False,
                        widget=field.widget,
                        label=field.label,
                        initial=field.initial,
                        help_text=field.help_text,
                    )

    def clean_email(self):
        email = self.cleaned_data.get('email', '').strip().lower()
        existing_user = User.objects.filter(email__iexact=email).first() if email else None
        if getattr(settings, 'DEMO_MODE', False):
            if existing_user:
                self.is_existing_faculty = True
                self.existing_user = existing_user
            else:
                self.is_existing_faculty = False
                self.existing_user = None
            return email

        if existing_user:
            # If the user exists and is a faculty member, allow claiming/activating account
            if existing_user.role == 'TEACHER':
                self.is_existing_faculty = True
                self.existing_user = existing_user
            else:
                raise forms.ValidationError("This email is already associated with another account role. Please use your faculty email address.")
        else:
            self.is_existing_faculty = False
            self.existing_user = None
        return email

    def clean_teacher_id(self):
        tid = self.cleaned_data.get('teacher_id', '').strip()
        if getattr(settings, 'DEMO_MODE', False):
            return tid
        email = self.cleaned_data.get('email', '').strip().lower()
        if tid:
            existing_teacher = Teacher.objects.filter(teacher_id__iexact=tid).first()
            if existing_teacher:
                if existing_teacher.user and existing_teacher.user.email.lower() == email:
                    # Same faculty member claiming their profile
                    pass
                else:
                    raise forms.ValidationError("This Faculty ID is already assigned to another teacher. Please leave blank to auto-generate or use your assigned ID.")
        return tid

    def clean(self):
        cleaned_data = super().clean()
        if getattr(settings, 'DEMO_MODE', False):
            if not cleaned_data.get('password'):
                cleaned_data['password'] = 'demo1234'
            return cleaned_data
        pwd = cleaned_data.get('password')
        cpwd = cleaned_data.get('confirm_password')
        if pwd and cpwd and pwd != cpwd:
            self.add_error('confirm_password', "Passwords do not match. Please ensure both passwords match.")
        return cleaned_data


class AdminRegistrationForm(forms.Form):
    first_name = forms.CharField(
        max_length=50,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'First Name',
            'required': 'required'
        })
    )
    last_name = forms.CharField(
        max_length=50,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Last Name',
            'required': 'required'
        })
    )
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'admin@college.edu',
            'required': 'required'
        })
    )
    username = forms.CharField(
        max_length=40,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Choose Admin Username',
            'required': 'required'
        })
    )
    admin_passcode = forms.CharField(
        required=True,
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter Institutional Security Key',
            'required': 'required'
        }),
        help_text="Verification passkey authorized for institutional administration."
    )
    password = forms.CharField(
        min_length=4,
        required=True,
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter chosen Admin Password (user choice)',
            'required': 'required',
            'id': 'adminRegPassword'
        })
    )
    confirm_password = forms.CharField(
        required=True,
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Re-enter Admin Password',
            'required': 'required',
            'id': 'adminRegConfirmPassword'
        })
    )

    def clean_email(self):
        email = self.cleaned_data.get('email', '').strip().lower()
        existing_user = User.objects.filter(email__iexact=email).first()
        if existing_user:
            if existing_user.role != 'ADMIN' and not existing_user.is_superuser:
                raise forms.ValidationError("This email is already registered to a non-admin account.")
            self.is_existing_admin = True
            self.existing_admin_user = existing_user
        else:
            self.is_existing_admin = False
            self.existing_admin_user = None
        return email

    def clean_username(self):
        uname = self.cleaned_data.get('username', '').strip()
        existing_user = User.objects.filter(username__iexact=uname).first()
        if existing_user:
            if existing_user.role != 'ADMIN' and not existing_user.is_superuser:
                raise forms.ValidationError("This username is already taken by another user.")
        return uname

    def clean_admin_passcode(self):
        code = self.cleaned_data.get('admin_passcode', '').strip()
        # Accept standard security passcodes for institutional admin verification
        valid_codes = ['BCET@ADMIN2026', 'ADMIN2026', 'BCET2026', 'admin123', 'bcetadmin']
        if code not in valid_codes:
            raise forms.ValidationError("Invalid Institutional Security Key. Please contact the campus IT administrator.")
        return code

    def clean(self):
        cleaned_data = super().clean()
        pwd = cleaned_data.get('password')
        cpwd = cleaned_data.get('confirm_password')
        if pwd and cpwd and pwd != cpwd:
            self.add_error('confirm_password', "Passwords do not match. Please ensure both passwords match.")
        return cleaned_data


class SetPasswordForm(forms.Form):
    """
    Self-service user input form allowing Students, Faculty, and Administrators
    to set or update their chosen security password.
    """
    ROLE_CHOICES = [
        ('STUDENT', 'Student'),
        ('TEACHER', 'Faculty / Teacher'),
        ('ADMIN', 'Administrator'),
    ]
    role = forms.ChoiceField(
        choices=ROLE_CHOICES,
        required=True,
        initial='STUDENT',
        widget=forms.Select(attrs={'class': 'form-select', 'id': 'setPassRoleSelect'})
    )
    identifier = forms.CharField(
        max_length=100,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter University Roll No, Faculty ID, Email, or Username',
            'id': 'setPassIdentifier'
        })
    )
    admin_passcode = forms.CharField(
        required=False,
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Institutional Security Key (Admin only)',
            'id': 'setPassAdminKey'
        })
    )
    new_password = forms.CharField(
        min_length=4,
        required=True,
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter chosen password of your choice',
            'id': 'setPassNew'
        })
    )
    confirm_password = forms.CharField(
        required=True,
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Confirm your chosen password',
            'id': 'setPassConfirm'
        })
    )

    def clean(self):
        cleaned_data = super().clean()
        role = cleaned_data.get('role')
        ident = cleaned_data.get('identifier', '').strip()
        admin_pass = cleaned_data.get('admin_passcode', '').strip()
        pwd = cleaned_data.get('new_password')
        cpwd = cleaned_data.get('confirm_password')

        if pwd and cpwd and pwd != cpwd:
            self.add_error('confirm_password', "Passwords do not match. Please ensure both passwords match.")

        if not ident or not role:
            return cleaned_data

        target_user = None

        if role == 'STUDENT':
            student = Student.objects.filter(
                Q(roll_number__iexact=ident) |
                Q(university_roll_number__iexact=ident) |
                Q(college_roll_number__iexact=ident) |
                Q(student_id__iexact=ident) |
                Q(user__email__iexact=ident) |
                Q(user__username__iexact=ident)
            ).select_related('user').first()
            if student and student.user:
                target_user = student.user
            else:
                self.add_error('identifier', "No registered student found matching this Roll Number, ID, or Email.")

        elif role == 'TEACHER':
            teacher = Teacher.objects.filter(
                Q(teacher_id__iexact=ident) |
                Q(user__email__iexact=ident) |
                Q(user__username__iexact=ident)
            ).select_related('user').first()
            if teacher and teacher.user:
                target_user = teacher.user
            else:
                # Also check direct User with role TEACHER
                user = User.objects.filter(role='TEACHER').filter(
                    Q(email__iexact=ident) | Q(username__iexact=ident)
                ).first()
                if user:
                    target_user = user
                else:
                    self.add_error('identifier', "No faculty account found matching this Faculty ID, Staff Email, or Username.")

        elif role == 'ADMIN':
            valid_codes = ['BCET@ADMIN2026', 'ADMIN2026', 'BCET2026', 'admin123', 'bcetadmin']
            if admin_pass not in valid_codes:
                self.add_error('admin_passcode', "Valid Institutional Security Key required to set Administrator credentials.")
            user = User.objects.filter(
                Q(email__iexact=ident) | Q(username__iexact=ident)
            ).filter(Q(role='ADMIN') | Q(is_superuser=True)).first()
            if user:
                target_user = user
            else:
                self.add_error('identifier', "No administrator account found matching this Email or Username.")

        cleaned_data['target_user'] = target_user
        return cleaned_data
