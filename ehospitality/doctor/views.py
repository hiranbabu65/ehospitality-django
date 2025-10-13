from django.shortcuts import render, redirect
from .models import Doctor, Prescription
from patient.models import Patient, Appointment
from .forms import PrescriptionForm, DoctorRegistrationForm
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib.auth import login
from django.contrib import messages

@login_required
def doctor_dashboard(request):
    try:
        doctor = Doctor.objects.get(user=request.user)
    except Doctor.DoesNotExist:
        return redirect('doctor_profile_create')  

    total_patients = Patient.objects.count()
    total_appointments = Appointment.objects.filter(doctor_name=doctor.user.username).count()
    total_prescriptions = Prescription.objects.filter(doctor=doctor).count()

    context = {
        'doctor': doctor,
        'total_patients': total_patients,
        'total_appointments': total_appointments,
        'total_prescriptions': total_prescriptions,
    }
    return render(request, 'doctor/doctor_dashboard.html', context)


def register_doctor(request):
    if request.method == 'POST':
        form = DoctorRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Doctor registration successful! Welcome to eHospitality.')
            return redirect('doctor_dashboard')
    else:
        form = DoctorRegistrationForm()
    
    return render(request, 'doctor/register.html', {'form': form})


@login_required
def patient_management(request):
    patients = Patient.objects.all()
    return render(request, 'doctor/patient_management.html', {'patients': patients})            
def appointment_schedule(request):
    try:
        doctor = Doctor.objects.get(user=request.user)
    except Doctor.DoesNotExist:
        return redirect('doctor_profile_create')  
    
   
    appointments = Appointment.objects.filter(doctor_name=doctor.user.username)
    return render(request, 'doctor/appointment_schedule.html', {'appointments': appointments})

def prescribe(request):
    try:
        doctor = Doctor.objects.get(user=request.user)
    except Doctor.DoesNotExist:
        return redirect('doctor_profile_create')  

    if request.method == "POST":
        form = PrescriptionForm(request.POST)
        if form.is_valid():
            prescription = form.save(commit=False)
            prescription.doctor = doctor
            prescription.save()
            return redirect('prescription_list')
    else:
        form = PrescriptionForm()
    return render(request, 'doctor/prescribe.html', {'form': form})


def prescription_list(request):
    doctor = Doctor.objects.get(user=request.user)
    prescriptions = Prescription.objects.filter(doctor=doctor)
    return render(request, 'doctor/prescription_list.html', {'prescriptions': prescriptions})


@login_required
def doctor_profile_create(request):
    if request.method == "POST":
       
        doctor_name = request.POST.get('doctor_name')
        specialization = request.POST.get('specialization')
        phone = request.POST.get('phone')
        
        if doctor_name and specialization and phone:
            doctor = Doctor.objects.create(
                user=request.user,
                doctor_name=doctor_name,
                specialization=specialization,
                phone=phone
            )
            messages.success(request, f'Doctor profile created successfully for Dr. {doctor_name}!')
            return redirect('doctor_dashboard')
        else:
            messages.error(request, 'Please fill in all fields.')
    
    return render(request, 'doctor/doctor_register.html')
