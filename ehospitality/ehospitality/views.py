from django.shortcuts import render
from doctor.models import Doctor
from patient.models import Patient, Appointment
from django.db.models import Count


def home(request):
    return render(request, 'index.html')

def patient_dashboard(request):
    return render(request, "patient_dashboard.html")

def doctor_dashboard(request):
    return render(request, "doctor_dashboard.html")

def admin_dashboard(request):
    return render(request, "admin_dashboard.html")