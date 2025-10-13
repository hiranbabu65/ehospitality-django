import stripe
import json
from django.conf import settings
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from django.utils import timezone
from django.db import transaction

from .models import Payment, PaymentIntent, Refund, ServiceFee, DoctorFee
from .forms import AppointmentPaymentForm, RefundForm, ServiceFeeForm, DoctorFeeForm
from patient.models import Patient, Appointment


# Configure Stripe
stripe.api_key = settings.STRIPE_SECRET_KEY


@login_required
def create_payment_intent(request):
    """Create a Stripe Payment Intent for appointment booking"""
    if request.method == 'POST':
        try:
            # Get appointment data from form
            form = AppointmentPaymentForm(request.POST)
            if not form.is_valid():
                return JsonResponse({'error': 'Invalid form data'}, status=400)
            
            # Get patient
            try:
                patient = Patient.objects.get(user=request.user)
            except Patient.DoesNotExist:
                return JsonResponse({'error': 'Patient profile not found'}, status=400)
            
            # Calculate fee based on service type
            service_type = form.cleaned_data.get('service_type')
            doctor_name = form.cleaned_data['doctor_name']
            
            # Try to get doctor-specific fee first
            doctor_fee = DoctorFee.objects.filter(
                doctor_name=doctor_name,
                service_fee__service_type=service_type,
                is_active=True
            ).first()
            
            if doctor_fee:
                fee_amount = doctor_fee.get_fee()
            else:
                # Fall back to service fee
                service_fee = ServiceFee.objects.filter(
                    service_type=service_type,
                    is_active=True
                ).first()
                if service_fee:
                    fee_amount = service_fee.base_fee
                else:
                    # Use default fee
                    fee_amount = settings.APPOINTMENT_FEE
            
            # Create appointment first
            appointment = Appointment.objects.create(
                patient=patient,
                doctor_name=doctor_name,
                appointment_date=form.cleaned_data['appointment_date'],
                description=form.cleaned_data['description'],
                status='Scheduled'
            )
            
            # Create payment
            payment = Payment.objects.create(
                appointment=appointment,
                amount=fee_amount,
                currency='INR',
                status='pending',
                description=f"Payment for {service_type} appointment with {appointment.doctor_name}"
            )
            
            # Create Stripe Payment Intent
            intent = stripe.PaymentIntent.create(
                amount=int(payment.amount * 100),  # Convert to cents
                currency=payment.currency.lower(),
                metadata={
                    'appointment_id': appointment.id,
                    'payment_id': payment.id,
                    'patient_id': patient.id,
                    'service_type': service_type
                }
            )
            
            # Store Payment Intent
            payment_intent = PaymentIntent.objects.create(
                payment=payment,
                stripe_payment_intent_id=intent.id,
                client_secret=intent.client_secret,
                status=intent.status,
                amount=payment.amount,
                currency=payment.currency
            )
            
            return JsonResponse({
                'client_secret': intent.client_secret,
                'payment_intent_id': intent.id,
                'appointment_id': appointment.id,
                'amount': float(payment.amount)
            })
            
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
    
    return JsonResponse({'error': 'Method not allowed'}, status=405)


@login_required
def appointment_payment(request):
    """Display appointment booking form with payment"""
    if request.method == 'POST':
        form = AppointmentPaymentForm(request.POST)
        if form.is_valid():
            # This will be handled by AJAX in the template
            pass
    else:
        form = AppointmentPaymentForm()
    
    # Get available service types and their fees
    service_fees = ServiceFee.objects.filter(is_active=True)
    
    context = {
        'form': form,
        'stripe_publishable_key': settings.STRIPE_PUBLISHABLE_KEY,
        'appointment_fee': settings.APPOINTMENT_FEE,
        'service_fees': service_fees
    }
    return render(request, 'payments/appointment_payment.html', context)


@login_required
def payment_success(request):
    """Handle successful payment"""
    payment_intent_id = request.GET.get('payment_intent')
    
    if payment_intent_id:
        try:
            # Retrieve payment intent from Stripe
            intent = stripe.PaymentIntent.retrieve(payment_intent_id)
            
            if intent.status == 'succeeded':
                # Update payment status
                payment_intent = PaymentIntent.objects.get(
                    stripe_payment_intent_id=payment_intent_id
                )
                payment = payment_intent.payment
                payment.status = 'completed'
                payment.paid_at = timezone.now()
                payment.stripe_payment_intent_id = payment_intent_id
                payment.save()
                
                # Update payment intent
                payment_intent.status = intent.status
                payment_intent.save()
                
                messages.success(request, 'Payment successful! Your appointment has been booked.')
                return redirect('patient_dashboard')
            else:
                messages.error(request, 'Payment was not successful.')
                return redirect('appointment_payment')
                
        except Exception as e:
            messages.error(request, f'Error processing payment: {str(e)}')
            return redirect('appointment_payment')
    
    messages.error(request, 'Invalid payment information.')
    return redirect('appointment_payment')


@login_required
def payment_cancelled(request):
    """Handle cancelled payment"""
    messages.info(request, 'Payment was cancelled.')
    return redirect('appointment_payment')


@login_required
def payment_history(request):
    """Display payment history for the logged-in patient"""
    try:
        patient = Patient.objects.get(user=request.user)
        payments = Payment.objects.filter(appointment__patient=patient).order_by('-created_at')
    except Patient.DoesNotExist:
        payments = []
    
    context = {
        'payments': payments
    }
    return render(request, 'payments/payment_history.html', context)


@login_required
def payment_detail(request, payment_id):
    """Display detailed payment information"""
    payment = get_object_or_404(Payment, id=payment_id, appointment__patient__user=request.user)
    
    context = {
        'payment': payment
    }
    return render(request, 'payments/payment_detail.html', context)


@csrf_exempt
@require_POST
def stripe_webhook(request):
    """Handle Stripe webhooks"""
    payload = request.body
    sig_header = request.META.get('HTTP_STRIPE_SIGNATURE')
    
    try:
        event = stripe.Webhook.construct_event(
            payload, sig_header, settings.STRIPE_WEBHOOK_SECRET
        )
    except ValueError:
        return HttpResponse(status=400)
    except stripe.error.SignatureVerificationError:
        return HttpResponse(status=400)
    
    # Handle the event
    if event['type'] == 'payment_intent.succeeded':
        payment_intent = event['data']['object']
        handle_payment_intent_succeeded(payment_intent)
    elif event['type'] == 'payment_intent.payment_failed':
        payment_intent = event['data']['object']
        handle_payment_intent_failed(payment_intent)
    
    return HttpResponse(status=200)


def handle_payment_intent_succeeded(payment_intent):
    """Handle successful payment intent"""
    try:
        payment_intent_obj = PaymentIntent.objects.get(
            stripe_payment_intent_id=payment_intent['id']
        )
        payment = payment_intent_obj.payment
        payment.status = 'completed'
        payment.paid_at = timezone.now()
        payment.save()
        
        payment_intent_obj.status = payment_intent['status']
        payment_intent_obj.save()
    except PaymentIntent.DoesNotExist:
        pass


def handle_payment_intent_failed(payment_intent):
    """Handle failed payment intent"""
    try:
        payment_intent_obj = PaymentIntent.objects.get(
            stripe_payment_intent_id=payment_intent['id']
        )
        payment = payment_intent_obj.payment
        payment.status = 'failed'
        payment.save()
        
        payment_intent_obj.status = payment_intent['status']
        payment_intent_obj.save()
    except PaymentIntent.DoesNotExist:
        pass


@login_required
def create_refund(request, payment_id):
    """Create a refund for a payment"""
    payment = get_object_or_404(Payment, id=payment_id, appointment__patient__user=request.user)
    
    if request.method == 'POST':
        form = RefundForm(request.POST, payment=payment)
        if form.is_valid():
            try:
                # Create Stripe refund
                refund = stripe.Refund.create(
                    payment_intent=payment.stripe_payment_intent_id,
                    amount=int(form.cleaned_data['amount'] * 100),
                    reason=form.cleaned_data['reason'] or 'requested_by_customer'
                )
                
                # Create refund record
                refund_obj = form.save(commit=False)
                refund_obj.payment = payment
                refund_obj.stripe_refund_id = refund.id
                refund_obj.save()
                
                messages.success(request, 'Refund request submitted successfully.')
                return redirect('payment_detail', payment_id=payment.id)
                
            except Exception as e:
                messages.error(request, f'Error creating refund: {str(e)}')
    else:
        form = RefundForm(payment=payment)
    
    context = {
        'form': form,
        'payment': payment
    }
    return render(request, 'payments/create_refund.html', context)


# Fee Management Views (Admin only)
@login_required
def service_fee_list(request):
    """List all service fees"""
    if not request.user.is_staff:
        messages.error(request, 'Access denied.')
        return redirect('home')
    
    service_fees = ServiceFee.objects.all()
    context = {
        'service_fees': service_fees
    }
    return render(request, 'payments/service_fee_list.html', context)


@login_required
def service_fee_create(request):
    """Create a new service fee"""
    if not request.user.is_staff:
        messages.error(request, 'Access denied.')
        return redirect('home')
    
    if request.method == 'POST':
        form = ServiceFeeForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Service fee created successfully.')
            return redirect('service_fee_list')
    else:
        form = ServiceFeeForm()
    
    context = {
        'form': form,
        'title': 'Create Service Fee'
    }
    return render(request, 'payments/service_fee_form.html', context)


@login_required
def doctor_fee_list(request):
    """List all doctor fees"""
    if not request.user.is_staff:
        messages.error(request, 'Access denied.')
        return redirect('home')
    
    doctor_fees = DoctorFee.objects.all()
    context = {
        'doctor_fees': doctor_fees
    }
    return render(request, 'payments/doctor_fee_list.html', context)


@login_required
def doctor_fee_create(request):
    """Create a new doctor fee"""
    if not request.user.is_staff:
        messages.error(request, 'Access denied.')
        return redirect('home')
    
    if request.method == 'POST':
        form = DoctorFeeForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Doctor fee created successfully.')
            return redirect('doctor_fee_list')
    else:
        form = DoctorFeeForm()
    
    context = {
        'form': form,
        'title': 'Create Doctor Fee'
    }
    return render(request, 'payments/doctor_fee_form.html', context)


def get_fee_amount(request):
    """API endpoint to get fee amount based on doctor and service type"""
    doctor_name = request.GET.get('doctor_name')
    service_type = request.GET.get('service_type')
    
    if not doctor_name or not service_type:
        return JsonResponse({'error': 'Doctor name and service type required'}, status=400)
    
    # Try to get doctor-specific fee first
    doctor_fee = DoctorFee.objects.filter(
        doctor_name=doctor_name,
        service_fee__service_type=service_type,
        is_active=True
    ).first()
    
    if doctor_fee:
        fee_amount = doctor_fee.get_fee()
    else:
        # Fall back to service fee
        service_fee = ServiceFee.objects.filter(
            service_type=service_type,
            is_active=True
        ).first()
        if service_fee:
            fee_amount = service_fee.base_fee
        else:
            # Use default fee
            fee_amount = settings.APPOINTMENT_FEE
    
    return JsonResponse({
        'amount': float(fee_amount),
        'currency': 'INR'
    })