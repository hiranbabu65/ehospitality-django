from django.contrib import admin
from .models import Payment, PaymentIntent, Refund, ServiceFee, DoctorFee


@admin.register(ServiceFee)
class ServiceFeeAdmin(admin.ModelAdmin):
    list_display = ['service_name', 'service_type', 'base_fee', 'currency', 'is_active', 'created_at']
    list_filter = ['service_type', 'is_active', 'currency', 'created_at']
    search_fields = ['service_name', 'description']
    list_editable = ['base_fee', 'is_active']
    ordering = ['service_name']


@admin.register(DoctorFee)
class DoctorFeeAdmin(admin.ModelAdmin):
    list_display = ['doctor_name', 'service_fee', 'custom_fee', 'calculated_fee', 'is_active', 'created_at']
    list_filter = ['is_active', 'service_fee__service_type', 'created_at']
    search_fields = ['doctor_name', 'service_fee__service_name']
    list_editable = ['custom_fee', 'is_active']
    ordering = ['doctor_name', 'service_fee']
    
    def calculated_fee(self, obj):
        return f"₹{obj.get_fee()}"
    calculated_fee.short_description = 'Final Fee'


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ['id', 'appointment', 'amount', 'currency', 'status', 'payment_method', 'created_at']
    list_filter = ['status', 'payment_method', 'currency', 'created_at']
    search_fields = ['appointment__patient__user__username', 'appointment__doctor_name', 'stripe_payment_intent_id']
    readonly_fields = ['created_at', 'updated_at', 'paid_at']
    ordering = ['-created_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('appointment', 'amount', 'currency', 'status', 'payment_method')
        }),
        ('Stripe Information', {
            'fields': ('stripe_payment_intent_id', 'stripe_charge_id', 'stripe_customer_id'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at', 'paid_at'),
            'classes': ('collapse',)
        }),
        ('Additional Information', {
            'fields': ('description', 'metadata'),
            'classes': ('collapse',)
        })
    )


@admin.register(PaymentIntent)
class PaymentIntentAdmin(admin.ModelAdmin):
    list_display = ['id', 'payment', 'stripe_payment_intent_id', 'status', 'amount', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['stripe_payment_intent_id', 'payment__appointment__patient__user__username']
    readonly_fields = ['created_at', 'updated_at']
    ordering = ['-created_at']


@admin.register(Refund)
class RefundAdmin(admin.ModelAdmin):
    list_display = ['id', 'payment', 'amount', 'status', 'reason', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['payment__appointment__patient__user__username', 'stripe_refund_id']
    readonly_fields = ['created_at', 'updated_at']
    ordering = ['-created_at']