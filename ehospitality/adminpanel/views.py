from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.contrib import messages
from django.http import JsonResponse
from .models import Facility, AdminAppointment
from .forms import FacilityForm, AdminAppointmentForm, UserEditForm, UserCreateForm
from django.contrib.auth.decorators import login_required
from patient.models import Patient, Appointment
from doctor.models import Doctor


@login_required
def admin_dashboard(request):
   
    if not request.user.is_staff and not request.user.is_superuser:
        messages.error(request, 'You do not have permission to access the admin panel.')
        return redirect('home')
    
    total_patients = Patient.objects.count()
    total_doctors = Doctor.objects.count()
    total_appointments = Appointment.objects.count()
    total_facilities = Facility.objects.count()

    context = {
        'total_patients': total_patients,
        'total_doctors': total_doctors,
        'total_appointments': total_appointments,
        'total_facilities': total_facilities,
    }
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
