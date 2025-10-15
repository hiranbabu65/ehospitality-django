from django.shortcuts import render, redirect
from .models import Doctor, Prescription
from patient.models import Patient, Appointment
from .forms import PrescriptionForm, DoctorRegistrationForm
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib.auth import login
from django.contrib import messages
from django.utils import timezone
from datetime import datetime, timedelta

@login_required
def doctor_dashboard(request):
    # Redirect admin users to admin dashboard
    if request.user.is_staff or request.user.is_superuser:
        return redirect('admin_dashboard')
    
    try:
        doctor = Doctor.objects.get(user=request.user)
        total_patients = Patient.objects.count()
        total_appointments = Appointment.objects.filter(doctor_name=doctor.user.username).count()
        total_prescriptions = Prescription.objects.filter(doctor=doctor).count()
        
        # Get today's appointments
        today = timezone.now().date()
        todays_appointments = Appointment.objects.filter(
            doctor_name=doctor.user.username,
            appointment_date__date=today
        ).order_by('appointment_date')

        context = {
            'doctor': doctor,
            'total_patients': total_patients,
            'total_appointments': total_appointments,
            'total_prescriptions': total_prescriptions,
            'todays_appointments': todays_appointments,
        }
        return render(request, 'doctor/doctor_dashboard.html', context)
    except Doctor.DoesNotExist:
        # Show dashboard with message to create profile
        context = {
            'doctor': None,
            'total_patients': Patient.objects.count(),
            'total_appointments': 0,
            'total_prescriptions': 0,
            'todays_appointments': [],
            'profile_message': 'Please create your doctor profile to access full features.'
        }
        return render(request, 'doctor/doctor_dashboard.html', context)


def register_doctor(request):
    if request.method == 'POST':
        form = DoctorRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Doctor registration successful! Welcome to eHospitality.')
            return redirect('home')
    else:
        form = DoctorRegistrationForm()
    
    return render(request, 'doctor/register.html', {'form': form})


@login_required
def patient_management(request):
    # Redirect admin users to admin dashboard
    if request.user.is_staff or request.user.is_superuser:
        return redirect('admin_dashboard')
    
    try:
        doctor = Doctor.objects.get(user=request.user)
        
        # Get all patients with their related data
        patients = Patient.objects.select_related('user').all()
        
        # Get patient statistics
        total_patients = patients.count()
        male_patients = patients.filter(gender='Male').count()
        female_patients = patients.filter(gender='Female').count()
        
        # Get recent patients (last 30 days)
        from django.utils import timezone
        from datetime import timedelta
        thirty_days_ago = timezone.now() - timedelta(days=30)
        recent_patients = patients.filter(user__date_joined__gte=thirty_days_ago)
        
        # Get patients with recent appointments
        recent_appointments = Appointment.objects.filter(
            appointment_date__gte=thirty_days_ago
        ).select_related('patient', 'patient__user')
        
        # Get patients with medical histories
        patients_with_history = patients.filter(medicalhistory__isnull=False).distinct()
        
        # Get patients with prescriptions
        patients_with_prescriptions = patients.filter(prescription__isnull=False).distinct()
        
        context = {
            'doctor': doctor,
            'patients': patients,
            'total_patients': total_patients,
            'male_patients': male_patients,
            'female_patients': female_patients,
            'recent_patients': recent_patients,
            'recent_appointments': recent_appointments,
            'patients_with_history': patients_with_history,
            'patients_with_prescriptions': patients_with_prescriptions,
        }
        return render(request, 'doctor/patient_management.html', context)
    except Doctor.DoesNotExist:
        context = {
            'doctor': None,
            'patients': Patient.objects.all(),
            'total_patients': Patient.objects.count(),
            'male_patients': 0,
            'female_patients': 0,
            'recent_patients': [],
            'recent_appointments': [],
            'patients_with_history': [],
            'patients_with_prescriptions': [],
            'profile_message': 'Please create your doctor profile to access patient management features.'
        }
        return render(request, 'doctor/patient_management.html', context)            

def appointment_schedule(request):
    # Redirect admin users to admin dashboard
    if request.user.is_staff or request.user.is_superuser:
        return redirect('admin_dashboard')
    
    try:
        doctor = Doctor.objects.get(user=request.user)
        
        # Get all appointments for this doctor
        appointments = Appointment.objects.filter(doctor_name=doctor.user.username).select_related('patient', 'patient__user').order_by('appointment_date')
        
        # Get today's appointments
        today = timezone.now().date()
        todays_appointments = appointments.filter(appointment_date__date=today)
        
        # Get upcoming appointments (next 7 days)
        from datetime import timedelta
        week_from_now = today + timedelta(days=7)
        upcoming_appointments = appointments.filter(
            appointment_date__date__range=[today + timedelta(days=1), week_from_now]
        )
        
        # Get past appointments (last 30 days)
        thirty_days_ago = today - timedelta(days=30)
        past_appointments = appointments.filter(
            appointment_date__date__range=[thirty_days_ago, today - timedelta(days=1)]
        )
        
        # Get appointment statistics
        total_appointments = appointments.count()
        completed_appointments = appointments.filter(status='Completed').count()
        pending_appointments = appointments.filter(status='Pending').count()
        cancelled_appointments = appointments.filter(status='Cancelled').count()
        
        # Get appointments by status
        appointments_by_status = {
            'Pending': appointments.filter(status='Pending'),
            'Confirmed': appointments.filter(status='Confirmed'),
            'Completed': appointments.filter(status='Completed'),
            'Cancelled': appointments.filter(status='Cancelled'),
        }
        
        # Get appointments by time slots (morning, afternoon, evening)
        morning_appointments = todays_appointments.filter(appointment_date__hour__lt=12)
        afternoon_appointments = todays_appointments.filter(appointment_date__hour__gte=12, appointment_date__hour__lt=17)
        evening_appointments = todays_appointments.filter(appointment_date__hour__gte=17)
        
        context = {
            'doctor': doctor,
            'appointments': appointments,
            'todays_appointments': todays_appointments,
            'upcoming_appointments': upcoming_appointments,
            'past_appointments': past_appointments,
            'total_appointments': total_appointments,
            'completed_appointments': completed_appointments,
            'pending_appointments': pending_appointments,
            'cancelled_appointments': cancelled_appointments,
            'appointments_by_status': appointments_by_status,
            'morning_appointments': morning_appointments,
            'afternoon_appointments': afternoon_appointments,
            'evening_appointments': evening_appointments,
            'today': today,
        }
        return render(request, 'doctor/appointment_schedule.html', context)
    except Doctor.DoesNotExist:
        context = {
            'doctor': None,
            'appointments': [],
            'todays_appointments': [],
            'upcoming_appointments': [],
            'past_appointments': [],
            'total_appointments': 0,
            'completed_appointments': 0,
            'pending_appointments': 0,
            'cancelled_appointments': 0,
            'appointments_by_status': {},
            'morning_appointments': [],
            'afternoon_appointments': [],
            'evening_appointments': [],
            'today': timezone.now().date(),
            'profile_message': 'Please create your doctor profile to view appointment schedules.'
        }
        return render(request, 'doctor/appointment_schedule.html', context)

def prescribe(request):
    try:
        doctor = Doctor.objects.get(user=request.user)
        if request.method == "POST":
            form = PrescriptionForm(request.POST)
            if form.is_valid():
                prescription = form.save(commit=False)
                prescription.doctor = doctor
                prescription.save()
                return redirect('prescription_list')
        else:
            form = PrescriptionForm()
        context = {
            'form': form,
            'doctor': doctor
        }
    except Doctor.DoesNotExist:
        form = PrescriptionForm()
        context = {
            'form': form,
            'doctor': None,
            'profile_message': 'Please create your doctor profile to prescribe medications.'
        }
    
    return render(request, 'doctor/prescribe.html', context)


def prescription_list(request):
    try:
        doctor = Doctor.objects.get(user=request.user)
        prescriptions = Prescription.objects.filter(doctor=doctor)
        context = {
            'prescriptions': prescriptions,
            'doctor': doctor
        }
    except Doctor.DoesNotExist:
        context = {
            'prescriptions': [],
            'doctor': None,
            'profile_message': 'Please create your doctor profile to view prescriptions.'
        }
    
    return render(request, 'doctor/prescription_list.html', context)


@login_required
def doctor_profile_create(request):
    if request.method == "POST":
       
        doctor_name = request.POST.get('name')
        specialization = request.POST.get('specialization')
        phone = request.POST.get('phone')
        
        if doctor_name and specialization and phone:
            doctor = Doctor.objects.create(
                user=request.user,
                name=doctor_name,
                specialization=specialization,
                phone=phone
            )
            messages.success(request, f'Doctor profile created successfully for Dr. {doctor_name}!')
            return redirect('home')
        else:
            messages.error(request, 'Please fill in all fields.')
    
    return render(request, 'doctor/doctor_register.html')
