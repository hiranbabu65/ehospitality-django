from django import forms
from .models import Patient, Appointment, Billing, MedicalHistory
import re

class PatientRegistrationForm(forms.Form):
    username = forms.CharField(max_length=150)
    email = forms.EmailField()
    password = forms.CharField(widget=forms.PasswordInput)
    age = forms.IntegerField()
    gender = forms.ChoiceField(choices=[('Male', 'Male'), ('Female', 'Female'), ('Other', 'Other')])
    phone = forms.CharField(max_length=10, min_length=10)
    
    def clean_phone(self):
        phone = self.cleaned_data.get('phone')
        if phone:
            # Remove all non-digit characters for validation
            phone_digits = re.sub(r'\D', '', phone)
            if len(phone_digits) != 10:
                raise forms.ValidationError('Phone number must contain exactly 10 digits.')
        return phone

class AppointmentForm(forms.ModelForm):
    class Meta:
        model = Appointment
        fields = ['doctor_name', 'appointment_date', 'status']
        widgets = {
            'appointment_date': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
        }

class BillingForm(forms.ModelForm):
    class Meta:
        model = Billing
        fields = ['patient', 'amount', 'insurance_info']
        widgets = {
            'insurance_info': forms.Textarea(attrs={'rows': 3}),
        }

class MedicalHistoryForm(forms.ModelForm):
    class Meta:
        model = MedicalHistory
        fields = ['diagnosis', 'medications', 'allergies', 'treatment_history']
        widgets = {
            'diagnosis': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter diagnosis'}),
            'medications': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'List current medications'}),
            'allergies': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'List any known allergies'}),
            'treatment_history': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Describe treatment history and recommendations'}),
        }