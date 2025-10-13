from django.db import models
from django.contrib.auth.models import User
# Ensure the correct import path for Appointment model
from patient.models import Appointment

class Facility(models.Model):
    name = models.CharField(max_length=100)
    location = models.CharField(max_length=200)
    department = models.CharField(max_length=100)
    resources = models.TextField()

    def __str__(self):
        return f"{self.name} - {self.department}"


class AdminAppointment(models.Model):
    appointment = models.OneToOneField(Appointment, on_delete=models.CASCADE)
    assigned_doctor = models.CharField(max_length=100)
    status = models.CharField(
        max_length=20,
        choices=[("Pending", "Pending"), ("Approved", "Approved"), ("Rejected", "Rejected")],
        default="Pending"
    )
    def __str__(self):
       
        try:
            username = self.appointment.patient.user.username
        except AttributeError:
            username = "Unknown"
        return f"{username} - {self.status}"
