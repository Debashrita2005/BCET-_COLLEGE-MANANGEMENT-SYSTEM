from django.urls import path
from . import views

app_name = 'fees'

urlpatterns = [
    path('', views.fee_list, name='fee_list'),
    path('add/', views.fee_add, name='fee_add'),
    path('<int:pk>/edit/', views.fee_edit, name='fee_edit'),
    path('<int:pk>/payment/', views.record_payment, name='record_payment'),
    path('<int:pk>/receipt/', views.fee_receipt, name='fee_receipt'),
    path('<int:pk>/delete/', views.fee_delete, name='fee_delete'),
    path('my-fees/', views.student_fees, name='student_fees'),
]
