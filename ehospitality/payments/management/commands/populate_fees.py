from django.core.management.base import BaseCommand
from payments.models import ServiceFee, DoctorFee


class Command(BaseCommand):
    help = 'Populate default service fees and doctor fees'

    def handle(self, *args, **options):
        # Create default service fees
        service_fees = [
            {
                'service_name': 'General Consultation',
                'service_type': 'consultation',
                'base_fee': 500.00,
                'currency': 'INR',
                'description': 'Standard consultation with general practitioner'
            },
            {
                'service_name': 'Follow-up Visit',
                'service_type': 'follow_up',
                'base_fee': 1000.00,
                'currency': 'INR',
                'description': 'Follow-up appointment for existing patients'
            },
            {
                'service_name': 'Emergency Consultation',
                'service_type': 'emergency',
                'base_fee': 2500.00,
                'currency': 'INR',
                'description': 'Emergency consultation with immediate attention'
            },
            {
                'service_name': 'Cardiology Specialist',
                'service_type': 'specialist',
                'base_fee': 5000.00,
                'currency': 'INR',
                'description': 'Consultation with cardiology specialist'
            },
            {
                'service_name': 'Orthopedic Specialist',
                'service_type': 'specialist',
                'base_fee': 6000.00,
                'currency': 'INR',
                'description': 'Consultation with orthopedic specialist'
            },
            {
                'service_name': 'Minor Surgery',
                'service_type': 'surgery',
                'base_fee': 25000.00,
                'currency': 'INR',
                'description': 'Minor surgical procedures'
            },
            {
                'service_name': 'Blood Test',
                'service_type': 'lab_test',
                'base_fee': 1250.00,
                'currency': 'INR',
                'description': 'Standard blood test panel'
            },
            {
                'service_name': 'X-Ray',
                'service_type': 'imaging',
                'base_fee': 2000.00,
                'currency': 'INR',
                'description': 'X-ray imaging service'
            },
            {
                'service_name': 'MRI Scan',
                'service_type': 'imaging',
                'base_fee': 4500.00,
                'currency': 'INR',
                'description': 'MRI imaging service'
            }
        ]

        for fee_data in service_fees:
            service_fee, created = ServiceFee.objects.get_or_create(
                service_name=fee_data['service_name'],
                defaults=fee_data
            )
            if created:
                self.stdout.write(
                    self.style.SUCCESS(f'Created service fee: {service_fee.service_name}')
                )
            else:
                self.stdout.write(
                    self.style.WARNING(f'Service fee already exists: {service_fee.service_name}')
                )

        # Create some sample doctor fees
        doctor_fees = [
            {
                'doctor_name': 'Dr. Smith',
                'service_fee': ServiceFee.objects.get(service_name='General Consultation'),
                'custom_fee': 1500.00
            },
            {
                'doctor_name': 'Dr. Johnson',
                'service_fee': ServiceFee.objects.get(service_name='Cardiology Specialist'),
                'custom_fee': 2000.00
            },
            {
                'doctor_name': 'Dr. Brown',
                'service_fee': ServiceFee.objects.get(service_name='Orthopedic Specialist'),
                'custom_fee': 2000.00
            },
            {
                'doctor_name': 'Dr. Wilson',
                'service_fee': ServiceFee.objects.get(service_name='Emergency Consultation'),
                'custom_fee': 2500.00
            }
        ]

        for fee_data in doctor_fees:
            doctor_fee, created = DoctorFee.objects.get_or_create(
                doctor_name=fee_data['doctor_name'],
                service_fee=fee_data['service_fee'],
                defaults=fee_data
            )
            if created:
                self.stdout.write(
                    self.style.SUCCESS(f'Created doctor fee: {doctor_fee.doctor_name} - {doctor_fee.service_fee.service_name}')
                )
            else:
                self.stdout.write(
                    self.style.WARNING(f'Doctor fee already exists: {doctor_fee.doctor_name} - {doctor_fee.service_fee.service_name}')
                )

        self.stdout.write(
            self.style.SUCCESS('Successfully populated service fees and doctor fees!')
        )
