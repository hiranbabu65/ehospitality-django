from django.shortcuts import render
from doctor.models import Doctor
from patient.models import Patient, Appointment
from django.db.models import Count


def home(request):
    
    doctors = Doctor.objects.all()[:3]  
    
    
    total_patients = Patient.objects.count()
    total_doctors = Doctor.objects.count()
    total_appointments = Appointment.objects.count()
    
    
    departments = Doctor.objects.values_list('specialization', flat=True).distinct()[:6]
    
    context = {
        'doctors': doctors,
        'total_patients': total_patients,
        'total_doctors': total_doctors,
        'total_appointments': total_appointments,
        'departments': departments,
    }
    
    return render(request, 'index.html', context)

def patient_dashboard(request):
    return render(request, "patient_dashboard.html")

def doctor_dashboard(request):
    return render(request, "doctor_dashboard.html")

def admin_dashboard(request):
    return render(request, "admin_dashboard.html")