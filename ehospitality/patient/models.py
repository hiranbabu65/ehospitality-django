
from django.db import models
from django.contrib.auth.models import User


class Patient(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    age = models.IntegerField()
    gender = models.CharField(max_length=10)
    phone = models.CharField(max_length=10)
    address = models.TextField(blank=True, null=True)
    emergency_contact = models.CharField(max_length=100, blank=True, null=True)
    medical_conditions = models.TextField(blank=True, null=True)
    allergies = models.TextField(blank=True, null=True)
    current_medications = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.user.username


# Appointment Booking
class Appointment(models.Model):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE)
    doctor_name = models.CharField(max_length=100)
    appointment_date = models.DateTimeField()
    status = models.CharField(
        max_length=20,
        choices=[("Scheduled", "Scheduled"), ("Rescheduled", "Rescheduled"), ("Cancelled", "Cancelled")],
        default="Scheduled"
    )
    description = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.patient.user.username} - {self.doctor_name}"


# Medical History
class MedicalHistory(models.Model):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE)
    diagnosis = models.TextField()
    medications = models.TextField()
    allergies = models.TextField(blank=True, null=True)
    treatment_history = models.TextField()

    def __str__(self):
        return f"History of {self.patient.user.username}"


# Billing and Payments
class Billing(models.Model):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    date = models.DateField(auto_now_add=True)
    is_paid = models.BooleanField(default=False)
    insurance_info = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"Billing for {self.patient.user.username} - {self.amount}"


# Health Education Resources
class HealthResource(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    link = models.URLField(blank=True, null=True)

    def __str__(self):
        return self.title
