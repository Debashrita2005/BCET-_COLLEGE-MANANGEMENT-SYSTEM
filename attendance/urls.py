from django.urls import path
from . import views

app_name = 'attendance'

urlpatterns = [
    path('take/', views.take_attendance, name='take_attendance'),
    path('history/', views.attendance_history, name='attendance_history'),
    path('session/<int:pk>/', views.session_detail, name='session_detail'),
    path('my-attendance/', views.student_attendance, name='student_attendance'),
]
