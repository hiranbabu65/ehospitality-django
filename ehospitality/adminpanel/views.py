from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Count, Q, Sum
from django.utils import timezone
from datetime import datetime, timedelta
from .models import Facility, AdminAppointment
from .forms import FacilityForm, AdminAppointmentForm, UserEditForm, UserCreateForm
from django.contrib.auth.decorators import login_required
from patient.models import Patient, Appointment, MedicalHistory, Billing
from doctor.models import Doctor, Prescription


@login_required
def admin_dashboard(request):
   
    if not request.user.is_staff and not request.user.is_superuser:
        messages.error(request, 'You do not have permission to access the admin panel.')
        return redirect('home')
    
    # Basic stats
    total_patients = Patient.objects.count()
    total_doctors = Doctor.objects.count()
    total_appointments = Appointment.objects.count()
    total_facilities = Facility.objects.count()
    
    # Debug: Print the counts to console
    print(f"Debug - Total Patients: {total_patients}")
    print(f"Debug - Total Doctors: {total_doctors}")
    print(f"Debug - Total Appointments: {total_appointments}")
    print(f"Debug - Total Facilities: {total_facilities}")
    
    # Analytics data
    today = timezone.now().date()
    week_ago = today - timedelta(days=7)
    month_ago = today - timedelta(days=30)
    
    # Recent activity
    recent_appointments = Appointment.objects.filter(
        appointment_date__gte=week_ago
    ).count()
    
    # User activity
    active_users = User.objects.filter(is_active=True).count()
    staff_users = User.objects.filter(is_staff=True).count()
    
    # Today's appointments
    today_appointments = Appointment.objects.filter(
        appointment_date=today
    ).count()
    
    # Pending appointments
    pending_appointments = Appointment.objects.filter(
        status='Pending'
    ).count()

    context = {
        'total_patients': total_patients,
        'total_doctors': total_doctors,
        'total_appointments': total_appointments,
        'total_facilities': total_facilities,
        'active_users': active_users,
        'staff_users': staff_users,
        'recent_appointments': recent_appointments,
        'today_appointments': today_appointments,
        'pending_appointments': pending_appointments,
    }
    
    # Debug: Print context to console
    print(f"Debug - Context: {context}")
    return render(request, 'adminpanel/admin_dashboard.html', context)
def user_management(request):
    users = User.objects.all()
    return render(request, 'adminpanel/users.html', {'users': users})


def manage_facility(request):
    if request.method == "POST":
        form = FacilityForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('facility_list')
    else:
        form = FacilityForm()
    return render(request, 'adminpanel/facility_form.html', {'form': form})

def facility_list(request):
    facilities = Facility.objects.all()
    return render(request, 'adminpanel/facility_list.html', {'facilities': facilities})


def manage_appointment(request):
    if request.method == "POST":
        form = AdminAppointmentForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('appointment_list_admin')
    else:
        form = AdminAppointmentForm()
    return render(request, 'adminpanel/appointment_form.html', {'form': form})

def appointment_list(request):
    appointments = AdminAppointment.objects.all()
    return render(request, 'adminpanel/appointment_list.html', {'appointments': appointments})


@login_required
def user_view(request, user_id):
    """View user details"""
    user = get_object_or_404(User, id=user_id)
    context = {
        'user': user,
        'is_doctor': hasattr(user, 'doctor'),
        'is_patient': hasattr(user, 'patient'),
    }
    return render(request, 'adminpanel/user_detail.html', context)


@login_required
def user_edit(request, user_id):
    """Edit user details"""
    user = get_object_or_404(User, id=user_id)
    
    if request.method == 'POST':
        form = UserEditForm(request.POST, instance=user)
        if form.is_valid():
            form.save()
            messages.success(request, f'User {user.username} has been updated successfully!')
            return redirect('user_management')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = UserEditForm(instance=user)
    
    context = {
        'form': form,
        'user': user,
        'title': 'Edit User'
    }
    return render(request, 'adminpanel/user_form.html', context)


@login_required
def user_create(request):
    """Create new user"""
    if request.method == 'POST':
        form = UserCreateForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, f'User {user.username} has been created successfully!')
            return redirect('user_management')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = UserCreateForm()
    
    context = {
        'form': form,
        'title': 'Create New User'
    }
    return render(request, 'adminpanel/user_form.html', context)


@login_required
def user_delete(request, user_id):
    """Delete user with confirmation"""
    user = get_object_or_404(User, id=user_id)
    
    
    if user.is_staff:
        messages.error(request, 'Cannot delete staff users!')
        return redirect('user_management')
    
    if request.method == 'POST':
        username = user.username
        user.delete()
        messages.success(request, f'User {username} has been deleted successfully!')
        return redirect('user_management')
    
    context = {
        'user': user,
        'title': 'Delete User'
    }
    return render(request, 'adminpanel/user_confirm_delete.html', context)


@login_required
def user_toggle_active(request, user_id):
    """Toggle user active status via AJAX"""
    if request.method == 'POST':
        user = get_object_or_404(User, id=user_id)
        user.is_active = not user.is_active
        user.save()
        
        return JsonResponse({
            'success': True,
            'is_active': user.is_active,
            'message': f'User {user.username} is now {"active" if user.is_active else "inactive"}'
        })
    
    return JsonResponse({'success': False, 'message': 'Invalid request'})


# Analytics & Reports
@login_required
def analytics_dashboard(request):
    """Analytics dashboard with comprehensive reports"""
    if not request.user.is_staff and not request.user.is_superuser:
        messages.error(request, 'You do not have permission to access analytics.')
        return redirect('home')
    
    # Date ranges
    today = timezone.now().date()
    week_ago = today - timedelta(days=7)
    month_ago = today - timedelta(days=30)
    
    # Patient analytics
    total_patients = Patient.objects.count()
    new_patients_week = Patient.objects.filter(
        user__date_joined__gte=week_ago
    ).count()
    new_patients_month = Patient.objects.filter(
        user__date_joined__gte=month_ago
    ).count()
    
    # Doctor analytics
    total_doctors = Doctor.objects.count()
    active_doctors = Doctor.objects.filter(user__is_active=True).count()
    
    # Appointment analytics
    total_appointments = Appointment.objects.count()
    appointments_week = Appointment.objects.filter(
        appointment_date__gte=week_ago
    ).count()
    appointments_month = Appointment.objects.filter(
        appointment_date__gte=month_ago
    ).count()
    
    # Prescription analytics
    total_prescriptions = Prescription.objects.count()
    prescriptions_week = Prescription.objects.filter(
        date__gte=week_ago
    ).count()
    
    # Revenue analytics (if billing exists)
    total_bills = Billing.objects.count()
    total_revenue = Billing.objects.aggregate(
        total=Sum('amount')
    )['total'] or 0
    
    # Department analytics
    doctor_specializations = Doctor.objects.values('specialization').annotate(
        count=Count('id')
    ).order_by('-count')[:5]
    
    # Recent activity
    recent_appointments = Appointment.objects.filter(
        appointment_date__gte=week_ago
    ).order_by('-appointment_date')[:10]
    
    context = {
        'total_patients': total_patients,
        'new_patients_week': new_patients_week,
        'new_patients_month': new_patients_month,
        'total_doctors': total_doctors,
        'active_doctors': active_doctors,
        'total_appointments': total_appointments,
        'appointments_week': appointments_week,
        'appointments_month': appointments_month,
        'total_prescriptions': total_prescriptions,
        'prescriptions_week': prescriptions_week,
        'total_bills': total_bills,
        'total_revenue': total_revenue,
        'doctor_specializations': doctor_specializations,
        'recent_appointments': recent_appointments,
    }
    return render(request, 'adminpanel/analytics_dashboard.html', context)


# System Settings
@login_required
def system_settings(request):
    """System settings and configuration"""
    if not request.user.is_staff and not request.user.is_superuser:
        messages.error(request, 'You do not have permission to access system settings.')
        return redirect('home')
    
    # Get system information
    total_users = User.objects.count()
    active_users = User.objects.filter(is_active=True).count()
    staff_users = User.objects.filter(is_staff=True).count()
    superusers = User.objects.filter(is_superuser=True).count()
    
    # Database info
    total_patients = Patient.objects.count()
    total_doctors = Doctor.objects.count()
    total_appointments = Appointment.objects.count()
    total_prescriptions = Prescription.objects.count()
    
    context = {
        'total_users': total_users,
        'active_users': active_users,
        'staff_users': staff_users,
        'superusers': superusers,
        'total_patients': total_patients,
        'total_doctors': total_doctors,
        'total_appointments': total_appointments,
        'total_prescriptions': total_prescriptions,
    }
    return render(request, 'adminpanel/system_settings.html', context)


# Security & Access Control
@login_required
def security_dashboard(request):
    """Security dashboard and access control"""
    if not request.user.is_staff and not request.user.is_superuser:
        messages.error(request, 'You do not have permission to access security settings.')
        return redirect('home')
    
    # User access levels
    superusers = User.objects.filter(is_superuser=True)
    staff_users = User.objects.filter(is_staff=True, is_superuser=False)
    regular_users = User.objects.filter(is_staff=False, is_superuser=False)
    inactive_users = User.objects.filter(is_active=False)
    
    # Recent user activity
    recent_logins = User.objects.filter(
        last_login__gte=timezone.now() - timedelta(days=7)
    ).order_by('-last_login')[:10]
    
    # Permission analysis
    users_with_doctor_profiles = User.objects.filter(doctor__isnull=False).count()
    users_with_patient_profiles = User.objects.filter(patient__isnull=False).count()
    
    context = {
        'superusers': superusers,
        'staff_users': staff_users,
        'regular_users': regular_users,
        'inactive_users': inactive_users,
        'recent_logins': recent_logins,
        'users_with_doctor_profiles': users_with_doctor_profiles,
        'users_with_patient_profiles': users_with_patient_profiles,
    }
    return render(request, 'adminpanel/security_dashboard.html', context)
