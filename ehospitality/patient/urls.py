from django.urls import path
from django.views.generic import RedirectView
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', RedirectView.as_view(pattern_name='patient_dashboard', permanent=False)),
    path('login/', auth_views.LoginView.as_view(template_name='patient/login.html'), name="patient_login"),
    path('dashboard/', views.patient_dashboard, name="patient_dashboard"),
    path('register/', views.register_patient, name="register"),
    path('appointment/', views.book_appointment, name="appointment"),
    path('medical-history/', views.medical_history, name="medical_history"),
    path('add-medical-history/', views.add_medical_history, name="add_medical_history"),
    path('billing/', views.billing, name="billing"),
    path('add-bill/', views.add_bill, name="add_bill"),
    path('update-payment/', views.update_payment, name="update_payment"),
    path('resources/', views.health_resources, name="resources"),
]

