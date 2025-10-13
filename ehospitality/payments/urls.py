from django.urls import path
from . import views

urlpatterns = [
    path('appointment-payment/', views.appointment_payment, name='appointment_payment'),
    path('create-payment-intent/', views.create_payment_intent, name='create_payment_intent'),
    path('payment-success/', views.payment_success, name='payment_success'),
    path('payment-cancelled/', views.payment_cancelled, name='payment_cancelled'),
    path('payment-history/', views.payment_history, name='payment_history'),
    path('payment-detail/<int:payment_id>/', views.payment_detail, name='payment_detail'),
    path('create-refund/<int:payment_id>/', views.create_refund, name='create_refund'),
    path('stripe-webhook/', views.stripe_webhook, name='stripe_webhook'),
    
    
    path('service-fees/', views.service_fee_list, name='service_fee_list'),
    path('service-fees/create/', views.service_fee_create, name='service_fee_create'),
    path('doctor-fees/', views.doctor_fee_list, name='doctor_fee_list'),
    path('doctor-fees/create/', views.doctor_fee_create, name='doctor_fee_create'),
    path('get-fee-amount/', views.get_fee_amount, name='get_fee_amount'),
]
