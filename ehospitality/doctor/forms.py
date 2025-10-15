from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
import re
from .models import Prescription, Doctor

class DoctorRegistrationForm(UserCreationForm):
    first_name = forms.CharField(max_length=30, required=True, widget=forms.TextInput(attrs={'class': 'form-control'}))
    last_name = forms.CharField(max_length=30, required=True, widget=forms.TextInput(attrs={'class': 'form-control'}))
    email = forms.EmailField(required=True, widget=forms.EmailInput(attrs={'class': 'form-control'}))
    specialization = forms.CharField(max_length=100, required=True, widget=forms.TextInput(attrs={'class': 'form-control'}))
    experience_years = forms.IntegerField(required=True, widget=forms.NumberInput(attrs={'class': 'form-control'}))
    qualification = forms.CharField(max_length=200, required=True, widget=forms.TextInput(attrs={'class': 'form-control'}))
    phone_number = forms.CharField(
        max_length=10, 
        min_length=10, 
        required=True, 
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'pattern': '[0-9]{10}',
            'title': 'Enter exactly 10 digits'
        })
    )
    address = forms.CharField(required=True, widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3}))
    
    def clean_phone_number(self):
        phone = self.cleaned_data.get('phone_number')
        if phone:
            # Remove all non-digit characters for validation
            phone_digits = re.sub(r'\D', '', phone)
            if len(phone_digits) != 10:
                raise forms.ValidationError('Phone number must contain exactly 10 digits.')
        return phone

    class Meta:
        model = User
        fields = ('username', 'first_name', 'last_name', 'email', 'password1', 'password2')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update({'class': 'form-control'})
        self.fields['password1'].widget.attrs.update({'class': 'form-control'})
        self.fields['password2'].widget.attrs.update({'class': 'form-control'})

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        if commit:
            user.save()
            
            Doctor.objects.create(
                user=user,
                name=f"{user.first_name} {user.last_name}",
                specialization=self.cleaned_data['specialization'],
                phone=self.cleaned_data['phone_number']
            )
        return user

class PrescriptionForm(forms.ModelForm):
    # Enhanced medicine fields for structured input
    medicine_name = forms.CharField(
        max_length=200,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control medicine-input',
            'placeholder': 'Enter medicine name (e.g., Paracetamol)',
            'id': 'medicine-name'
        })
    )
    dosage = forms.CharField(
        max_length=100,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter dosage (e.g., 500mg)',
            'id': 'dosage'
        })
    )
    frequency = forms.CharField(
        max_length=100,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter frequency (e.g., 3 times daily)',
            'id': 'frequency'
        })
    )
    duration = forms.CharField(
        max_length=100,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter duration (e.g., 7 days)',
            'id': 'duration'
        })
    )
    
    # Pharmacy selection
    pharmacy = forms.ChoiceField(
        choices=[
            ('', 'Select Pharmacy'),
            ('pharmacy1', 'City Medical Pharmacy'),
            ('pharmacy2', 'Health Plus Pharmacy'),
            ('pharmacy3', 'MediCare Pharmacy'),
            ('pharmacy4', 'Wellness Pharmacy'),
        ],
        required=False,
        widget=forms.Select(attrs={
            'class': 'form-control',
            'id': 'pharmacy-select'
        })
    )
    
    # Drug interaction check
    check_interactions = forms.BooleanField(
        required=False,
        initial=True,
        widget=forms.CheckboxInput(attrs={
            'class': 'form-check-input',
            'id': 'check-interactions'
        })
    )
    
    # Emergency contact
    emergency_contact = forms.CharField(
        max_length=15,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Emergency contact number',
            'id': 'emergency-contact'
        })
    )

    class Meta:
        model = Prescription
        fields = ['patient', 'medicines', 'instructions', 'send_to_pharmacy']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['patient'].widget.attrs.update({'class': 'form-control'})
        self.fields['medicines'].widget.attrs.update({
            'class': 'form-control',
            'rows': 4,
            'placeholder': 'Structured medicine information will appear here...',
            'readonly': True
        })
        self.fields['instructions'].widget.attrs.update({
            'class': 'form-control',
            'rows': 4,
            'placeholder': 'Enter detailed instructions for the patient...'
        })
        self.fields['send_to_pharmacy'].widget.attrs.update({'class': 'form-check-input'})
