from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    path('', views.home_view, name='home'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('register/', views.register_view, name='register'),
    path('student/register/', views.register_view, name='student_register'),
    path('teacher/register/', views.register_view, name='teacher_register'),
    path('admin/register/', views.register_view, name='admin_register'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('dashboard/admin/', views.admin_dashboard_view, name='admin_dashboard'),
    path('dashboard/teacher/', views.teacher_dashboard_view, name='teacher_dashboard'),
    path('dashboard/student/', views.student_dashboard_view, name='student_dashboard'),
    path('profile/', views.profile_view, name='profile'),
    path('change-password/', views.change_password_view, name='change_password'),
    path('set-password/', views.set_password_view, name='set_password'),
    path('faculty/approve/<int:teacher_id>/', views.approve_faculty_view, name='approve_faculty'),
]
