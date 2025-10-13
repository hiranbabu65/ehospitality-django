from django.db import models
from django.contrib.auth.models import User
from patient.models import Patient


class Doctor(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=100, default='Dr. Unknown')
    specialization = models.CharField(max_length=100)
    phone = models.CharField(max_length=10)

    def __str__(self):
        return self.name


class Prescription(models.Model):
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE)
    patient = models.ForeignKey('patient.Patient', on_delete=models.CASCADE)
    date = models.DateField(auto_now_add=True)
    medicines = models.TextField()
    instructions = models.TextField()
    send_to_pharmacy = models.BooleanField(default=False)

    def __str__(self):
        return f"Prescription by {self.doctor.user.username} for {self.patient.user.username}"
