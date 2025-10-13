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
                doctor_name=f"{user.first_name} {user.last_name}",
                specialization=self.cleaned_data['specialization'],
                experience=self.cleaned_data['experience_years'],
                qualification=self.cleaned_data['qualification'],
                phone=self.cleaned_data['phone_number'],
                address=self.cleaned_data['address']
            )
        return user

class PrescriptionForm(forms.ModelForm):
    class Meta:
        model = Prescription
        fields = ['patient', 'medicines', 'instructions', 'send_to_pharmacy']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
