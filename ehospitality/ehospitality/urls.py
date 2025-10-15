"""
URL configuration for ehospitality project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.shortcuts import render, redirect
from django.contrib.auth import views as auth_views
from django.contrib.auth.decorators import login_required
from . import views

def index(request):
    # If user is logged in, redirect them to appropriate dashboard
    if request.user.is_authenticated:
        return login_redirect(request)
    return render(request, 'index.html')

def contact(request):
    return render(request, 'contact.html')

@login_required
def login_redirect(request):
    """Redirect users to appropriate dashboard based on their user type"""
    # Check if user is admin/staff first - ALWAYS redirect to admin dashboard
    if request.user.is_staff or request.user.is_superuser:
        return redirect('admin_dashboard')
    
    # For non-admin users, check their role
    try:
        # Check if user is a doctor
        from doctor.models import Doctor
        doctor = Doctor.objects.get(user=request.user)
        return redirect('doctor_dashboard')
    except Doctor.DoesNotExist:
        try:
            # Check if user is a patient
            from patient.models import Patient
            patient = Patient.objects.get(user=request.user)
            return redirect('patient_dashboard')
        except Patient.DoesNotExist:
            # If neither doctor nor patient, show home page
            return render(request, 'index.html')
    except Exception as e:
        # If there's an error, show home page
        return render(request, 'index.html')

urlpatterns = [
    path('', index, name='home'),
    path('contact/', contact, name='contact'),
    path('admin/', admin.site.urls),
    path('patient/', include('patient.urls')),
    path('doctor/', include('doctor.urls')),
    path('adminpanel/', include('adminpanel.urls')),
    path('payments/', include('payments.urls')),
    path('accounts/login/', auth_views.LoginView.as_view(), name='login'),
    path('accounts/logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('accounts/profile/', index, name='profile_redirect'), 
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    
]

if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
