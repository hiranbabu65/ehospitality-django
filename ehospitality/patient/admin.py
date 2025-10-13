
from django.contrib import admin
from .models import Patient, Appointment, MedicalHistory, Billing, HealthResource

@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ('user', 'age', 'gender', 'phone')
    search_fields = ('user__username', 'user__email', 'phone')

@admin.register(Billing)
class BillingAdmin(admin.ModelAdmin):
    list_display = ('patient', 'amount', 'date', 'is_paid', 'insurance_info')
    list_filter = ('is_paid', 'date')
    search_fields = ('patient__user__username', 'insurance_info')
    list_editable = ('amount', 'is_paid')

@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ('patient', 'doctor_name', 'appointment_date', 'status')
    list_filter = ('status', 'appointment_date')
    search_fields = ('patient__user__username', 'doctor_name')

@admin.register(MedicalHistory)
class MedicalHistoryAdmin(admin.ModelAdmin):
    list_display = ('patient', 'diagnosis')
    search_fields = ('patient__user__username', 'diagnosis')

@admin.register(HealthResource)
class HealthResourceAdmin(admin.ModelAdmin):
    list_display = ('title', 'link')
    search_fields = ('title', 'description')

