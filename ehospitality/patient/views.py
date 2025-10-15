from django.shortcuts import render, redirect
from .models import Patient, MedicalHistory, Billing, HealthResource, Appointment
from .forms import  AppointmentForm, BillingForm, MedicalHistoryForm
from django.contrib.auth.models import User
from django.contrib.auth import login
from .forms import PatientRegistrationForm
from django.contrib.auth.decorators import login_required
from doctor.models import Prescription
from .forms import PatientRegistrationForm
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json



@login_required
def patient_dashboard(request):
    # Redirect admin users to admin dashboard
    if request.user.is_staff or request.user.is_superuser:
        return redirect('admin_dashboard')
    
    try:
        patient = Patient.objects.get(user=request.user)
        prescriptions = Prescription.objects.filter(patient=patient).order_by('-date')[:5]

        context = {
            'patient': patient,
            'prescriptions': prescriptions,
        }
        return render(request, 'patient/patient_dashboard.html', context)
    except Patient.DoesNotExist:
        # Show dashboard with message to create profile
        context = {
            'patient': None,
            'prescriptions': [],
            'profile_message': 'Please create your patient profile to access full features.'
        }
        return render(request, 'patient/patient_dashboard.html', context)

def register_patient(request):
    if request.method == "POST":
        
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        age = request.POST.get('age')
        gender = request.POST.get('gender')
        phone = request.POST.get('phone')
        address = request.POST.get('address')
        emergency_contact = request.POST.get('emergency_contact')
        medical_conditions = request.POST.get('medical_conditions')
        allergies = request.POST.get('allergies')
        current_medications = request.POST.get('current_medications')
        terms_accepted = request.POST.get('terms_accepted')
        
        errors = []
        
        if not username:
            errors.append('Username is required')
        elif User.objects.filter(username=username).exists():
            errors.append('Username already exists')
            
        if not email:
            errors.append('Email is required')
        elif User.objects.filter(email=email).exists():
            errors.append('Email already exists')
            
        if not password:
            errors.append('Password is required')
        elif len(password) < 8:
            errors.append('Password must be at least 8 characters long')
        elif password != confirm_password:
            errors.append('Passwords do not match')
            
        if not age:
            errors.append('Age is required')
        elif not age.isdigit() or int(age) < 0 or int(age) > 150:
            errors.append('Please enter a valid age')
            
        if not gender:
            errors.append('Gender is required')
            
        if not phone:
            errors.append('Phone number is required')
            
        if not terms_accepted:
            errors.append('You must accept the terms and conditions')
        
        if not errors:
            try:
               
                user = User.objects.create_user(
                    username=username,
                    email=email,
                    password=password,
                    first_name=first_name,
                    last_name=last_name
                )
                
                patient = Patient.objects.create(
                    user=user,
                    age=int(age),
                    gender=gender,
                    phone=phone,
                    address=address,
                    emergency_contact=emergency_contact,
                    medical_conditions=medical_conditions,
                    allergies=allergies,
                    current_medications=current_medications
                )
                
                
                login(request, user)
                return redirect('home')
                
            except Exception as e:
                errors.append(f'Registration failed: {str(e)}')
        
        context = {
            'errors': errors,
            'form_data': request.POST
        }
        return render(request, 'patient/register.html', context)
    
    
    return render(request, 'patient/register.html')

def book_appointment(request):
    if request.method == "POST":
        
        doctor_name = request.POST.get('doctor_name')
        appointment_date = request.POST.get('appointment_date')
        status = request.POST.get('status')
        description = request.POST.get('description')
        
        errors = []
        
        if not doctor_name:
            errors.append('Doctor name is required')
        if not appointment_date:
            errors.append('Appointment date is required')
        if not status:
            errors.append('Status is required')
            
        if not errors:
            try:
                patient = Patient.objects.get(user=request.user)
                appointment = Appointment.objects.create(
                    patient=patient,
                    doctor_name=doctor_name,
                    appointment_date=appointment_date,
                    status=status,
                    description=description
                )
                return redirect('home')
            except Patient.DoesNotExist:
                errors.append('Patient profile not found. Please register first.')
            except Exception as e:
                errors.append(f'Appointment booking failed: {str(e)}')
        
        
        context = {
            'errors': errors,
            'form_data': request.POST
        }
        return render(request, 'patient/appointment.html', context)
    
    
    return render(request, 'patient/appointment.html')



def medical_history(request):
    history = MedicalHistory.objects.filter(patient__user=request.user)
    return render(request, 'patient/medical_history.html', {'history': history})

@login_required
def add_medical_history(request):
    if request.method == "POST":
        form = MedicalHistoryForm(request.POST)
        if form.is_valid():
            medical_record = form.save(commit=False)
            try:
                patient = Patient.objects.get(user=request.user)
                medical_record.patient = patient
                medical_record.save()
                return redirect('medical_history')
            except Patient.DoesNotExist:
                messages.error(request, 'Please create your patient profile first.')
                return redirect('patient_dashboard')
    else:
        form = MedicalHistoryForm()
    
    return render(request, 'patient/add_medical_history.html', {'form': form})



def billing(request):
    bills = Billing.objects.filter(patient__user=request.user)
    return render(request, 'patient/billing.html', {'bills': bills})


def health_resources(request):
    
    if not HealthResource.objects.exists():
        HealthResource.objects.create(
            title="COVID-19 Prevention Guidelines",
            description="Essential guidelines to protect yourself and others from COVID-19. Learn about proper hand hygiene, social distancing, and mask usage.",
            link="https://www.who.int/emergencies/diseases/novel-coronavirus-2019/advice-for-public"
        )
        HealthResource.objects.create(
            title="Diabetes Management",
            description="Comprehensive guide to managing diabetes through diet, exercise, and medication. Includes meal planning and blood sugar monitoring tips.",
            link="https://www.diabetes.org/healthy-living"
        )
        HealthResource.objects.create(
            title="Heart Health Tips",
            description="Learn how to maintain a healthy heart through proper diet, regular exercise, and lifestyle modifications.",
            link="https://www.heart.org/en/healthy-living"
        )
        HealthResource.objects.create(
            title="Mental Health Awareness",
            description="Understanding mental health, recognizing signs of stress and anxiety, and learning coping strategies for better mental wellbeing.",
            link="https://www.nimh.nih.gov/health/topics"
        )
        HealthResource.objects.create(
            title="Child Nutrition Guide",
            description="Essential nutrition guidelines for children's healthy growth and development. Age-appropriate dietary recommendations.",
            link="https://www.cdc.gov/nutrition/infantandtoddlernutrition/index.html"
        )
        HealthResource.objects.create(
            title="Elderly Care Tips",
            description="Specialized care guidelines for elderly patients including medication management, fall prevention, and maintaining independence.",
            link="https://www.nia.nih.gov/health"
        )
    
    resources = HealthResource.objects.all()
    return render(request, 'patient/resources.html', {'resources': resources})


@login_required
@csrf_exempt
def update_payment(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            bill_id = data.get('bill_id')
            
           
            bill = Billing.objects.get(id=bill_id, patient__user=request.user)
            bill.is_paid = True
            bill.save()
            
            return JsonResponse({'success': True, 'message': 'Payment updated successfully'})
        except Billing.DoesNotExist:
            return JsonResponse({'success': False, 'message': 'Bill not found'})
        except Exception as e:
            return JsonResponse({'success': False, 'message': str(e)})
    
    return JsonResponse({'success': False, 'message': 'Invalid request method'})


@login_required
def add_bill(request):
    if request.method == 'POST':
        form = BillingForm(request.POST)
        if form.is_valid():
            bill = form.save(commit=False)
           
            try:
                patient = Patient.objects.get(user=request.user)
                bill.patient = patient
                bill.save()
                return redirect('billing')
            except Patient.DoesNotExist:
                messages.error(request, 'Please create your patient profile first.')
                return redirect('patient_dashboard')
    else:
        form = BillingForm()
    
    return render(request, 'patient/add_bill.html', {'form': form})
