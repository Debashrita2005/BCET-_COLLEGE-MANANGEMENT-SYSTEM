from django.urls import path
from . import views

app_name = 'marks'

urlpatterns = [
    path('', views.marks_list, name='marks_list'),
    path('enter/', views.enter_marks, name='enter_marks'),
    path('<int:pk>/edit/', views.mark_edit, name='mark_edit'),
    path('<int:pk>/delete/', views.mark_delete, name='mark_delete'),
    path('my-results/', views.student_results, name='student_results'),
]
