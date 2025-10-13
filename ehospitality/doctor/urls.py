from django.urls import path
from django.views.generic import RedirectView
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', RedirectView.as_view(pattern_name='doctor_dashboard', permanent=False)),
    path('login/', auth_views.LoginView.as_view(template_name='doctor/login.html'), name='doctor_login'),
    path('dashboard/', views.doctor_dashboard, name='doctor_dashboard'),
    path('register/', views.register_doctor, name='doctor_register'),
    path('profile-create/', views.doctor_profile_create, name='doctor_profile_create'),
    path('patients/', views.patient_management, name="patient_management"),
    path('appointments/', views.appointment_schedule, name="appointment_schedule"),
    path('prescribe/', views.prescribe, name="prescribe"),
    path('prescriptions/', views.prescription_list, name="prescription_list"),
]

