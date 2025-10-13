from django.contrib import admin

# Register your models here.

from .models import Doctor, Prescription

@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ('name', 'user', 'specialization', 'phone')
    list_filter = ('specialization',)
    search_fields = ('name', 'user__username', 'specialization', 'phone')
    list_editable = ('specialization', 'phone')

@admin.register(Prescription)
class PrescriptionAdmin(admin.ModelAdmin):
    list_display = ('doctor', 'patient', 'date', 'send_to_pharmacy')
    list_filter = ('date', 'send_to_pharmacy')
    search_fields = ('doctor__name', 'patient__user__username')
