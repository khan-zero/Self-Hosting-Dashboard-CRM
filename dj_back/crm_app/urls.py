from django.urls import path
from . import views

urlpatterns = [
    path('', views.home_view, name='home_view'),
    path('admin_dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('employee_dashboard/', views.employee_dashboard, name='employee_dashboard'),
    path('profile/', views.profile_view, name='profile'),
    path('tables/', views.tables_view, name='tables'),
    path('billing/', views.billing_view, name='billing'),
    path('update_config/', views.update_config, name='update_config'),
    path('upload_csv/', views.upload_csv, name='upload_csv'),
]
