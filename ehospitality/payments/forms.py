from django import forms
from .models import Payment, Refund, ServiceFee, DoctorFee


class PaymentForm(forms.ModelForm):
    """Form for creating payments"""
    class Meta:
        model = Payment
        fields = ['amount', 'currency', 'description']
        widgets = {
            'amount': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0.01'
            }),
            'currency': forms.Select(attrs={
                'class': 'form-control'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3
            })
        }


class RefundForm(forms.ModelForm):
    """Form for creating refunds"""
    class Meta:
        model = Refund
        fields = ['amount', 'reason']
        widgets = {
            'amount': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0.01'
            }),
            'reason': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Reason for refund (optional)'
            })
        }
    
    def __init__(self, *args, **kwargs):
        payment = kwargs.pop('payment', None)
        super().__init__(*args, **kwargs)
        if payment:
            self.fields['amount'].widget.attrs['max'] = str(payment.amount)
            self.fields['amount'].initial = payment.amount


class AppointmentPaymentForm(forms.Form):
    """Form for appointment payment with Stripe"""
    doctor_name = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter doctor name'
        })
    )
    appointment_date = forms.DateTimeField(
        widget=forms.DateTimeInput(attrs={
            'class': 'form-control',
            'type': 'datetime-local'
        })
    )
    service_type = forms.ChoiceField(
        choices=[('', 'Select Service Type')] + ServiceFee.SERVICE_TYPE_CHOICES,
        widget=forms.Select(attrs={
            'class': 'form-control',
            'id': 'service-type'
        })
    )
    description = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 3,
            'placeholder': 'Describe your symptoms or reason for appointment'
        })
    )
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Set minimum date to today
        from datetime import datetime
        self.fields['appointment_date'].widget.attrs['min'] = datetime.now().strftime('%Y-%m-%dT%H:%M')


class ServiceFeeForm(forms.ModelForm):
    """Form for managing service fees"""
    class Meta:
        model = ServiceFee
        fields = ['service_name', 'service_type', 'base_fee', 'currency', 'description', 'is_active']
        widgets = {
            'service_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter service name'
            }),
            'service_type': forms.Select(attrs={
                'class': 'form-control'
            }),
            'base_fee': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0.01'
            }),
            'currency': forms.Select(attrs={
                'class': 'form-control'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Service description'
            }),
            'is_active': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            })
        }


class DoctorFeeForm(forms.ModelForm):
    """Form for managing doctor-specific fees"""
    class Meta:
        model = DoctorFee
        fields = ['doctor_name', 'service_fee', 'custom_fee', 'is_active']
        widgets = {
            'doctor_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter doctor name'
            }),
            'service_fee': forms.Select(attrs={
                'class': 'form-control'
            }),
            'custom_fee': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0.01',
                'placeholder': 'Leave blank to use base service fee'
            }),
            'is_active': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            })
        }