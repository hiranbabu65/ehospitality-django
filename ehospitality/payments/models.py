from django.db import models
from django.conf import settings
from patient.models import Appointment


class Payment(models.Model):
    """Model to store payment information for appointments"""
    PAYMENT_STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('cancelled', 'Cancelled'),
        ('refunded', 'Refunded'),
    ]
    
    PAYMENT_METHOD_CHOICES = [
        ('stripe', 'Stripe'),
        ('cash', 'Cash'),
        ('insurance', 'Insurance'),
    ]
    
    appointment = models.OneToOneField(Appointment, on_delete=models.CASCADE, related_name='payment')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=3, default='INR')
    status = models.CharField(max_length=20, choices=PAYMENT_STATUS_CHOICES, default='pending')
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHOD_CHOICES, default='stripe')
    
    # Stripe specific fields
    stripe_payment_intent_id = models.CharField(max_length=255, blank=True, null=True)
    stripe_charge_id = models.CharField(max_length=255, blank=True, null=True)
    stripe_customer_id = models.CharField(max_length=255, blank=True, null=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    paid_at = models.DateTimeField(blank=True, null=True)
    
    # Additional information
    description = models.TextField(blank=True, null=True)
    metadata = models.JSONField(default=dict, blank=True)
    
    def __str__(self):
        return f"Payment for {self.appointment} - ${self.amount} ({self.status})"
    
    class Meta:
        ordering = ['-created_at']


class PaymentIntent(models.Model):
    """Model to track Stripe Payment Intents"""
    payment = models.ForeignKey(Payment, on_delete=models.CASCADE, related_name='payment_intents')
    stripe_payment_intent_id = models.CharField(max_length=255, unique=True)
    client_secret = models.CharField(max_length=255)
    status = models.CharField(max_length=50)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=3, default='INR')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"PaymentIntent {self.stripe_payment_intent_id} - {self.status}"


class Refund(models.Model):
    """Model to track refunds"""
    REFUND_STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('succeeded', 'Succeeded'),
        ('failed', 'Failed'),
        ('cancelled', 'Cancelled'),
    ]
    
    payment = models.ForeignKey(Payment, on_delete=models.CASCADE, related_name='refunds')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    reason = models.CharField(max_length=100, blank=True, null=True)
    status = models.CharField(max_length=20, choices=REFUND_STATUS_CHOICES, default='pending')
    stripe_refund_id = models.CharField(max_length=255, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Refund for {self.payment} - ${self.amount} ({self.status})"


class ServiceFee(models.Model):
    """Model to manage different service fees"""
    SERVICE_TYPE_CHOICES = [
        ('consultation', 'Consultation'),
        ('follow_up', 'Follow-up'),
        ('emergency', 'Emergency'),
        ('specialist', 'Specialist'),
        ('surgery', 'Surgery'),
        ('lab_test', 'Lab Test'),
        ('imaging', 'Imaging'),
        ('other', 'Other'),
    ]
    
    service_name = models.CharField(max_length=100)
    service_type = models.CharField(max_length=20, choices=SERVICE_TYPE_CHOICES)
    base_fee = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=3, default='INR')
    description = models.TextField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.service_name} - ${self.base_fee}"
    
    class Meta:
        ordering = ['service_name']


class DoctorFee(models.Model):
    """Model to manage doctor-specific fees"""
    doctor_name = models.CharField(max_length=100)
    service_fee = models.ForeignKey(ServiceFee, on_delete=models.CASCADE)
    custom_fee = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def get_fee(self):
        """Return custom fee if set, otherwise return base service fee"""
        return self.custom_fee if self.custom_fee else self.service_fee.base_fee
    
    def __str__(self):
        return f"{self.doctor_name} - {self.service_fee.service_name} - ${self.get_fee()}"
    
    class Meta:
        unique_together = ['doctor_name', 'service_fee']
        ordering = ['doctor_name', 'service_fee']