from django.core.management.base import BaseCommand
from billing.models import (
    Customer, Item, AnodisingType, Thickness, Color, ProcessCharge
)


class Command(BaseCommand):
    help = 'Load sample data into the database'

    def handle(self, *args, **options):
        # Create sample customers
        customers_data = [
            {
                'name': 'ABC Manufacturing Ltd',
                'phone': '9876543210',
                'email': 'contact@abc.com',
                'address': 'Industrial Area, Mumbai',
                'gst_number': 'GST123456789'
            },
            {
                'name': 'XYZ Industries',
                'phone': '9123456789',
                'email': 'info@xyz.com',
                'address': 'Commercial Zone, Delhi',
                'gst_number': 'GST987654321'
            },
            {
                'name': 'PQR Engineering',
                'phone': '9988776655',
                'email': 'sales@pqr.com',
                'address': 'Tech Park, Bangalore',
                'gst_number': 'GST555666777'
            },
        ]

        for customer_data in customers_data:
            Customer.objects.get_or_create(**customer_data)

        self.stdout.write(self.style.SUCCESS('✓ Created sample customers'))

        # Create sample items
        items_data = [
            {'name': 'Aluminium Sheet', 'unit': 'Nos', 'alloy_type': '6061-T6'},
            {'name': 'Aluminium Profile', 'unit': 'Kg', 'alloy_type': '6063-T5'},
            {'name': 'Aluminium Extrusion', 'unit': 'Sq.ft', 'alloy_type': '5005-H34'},
            {'name': 'Round Aluminium Rod', 'unit': 'Kg', 'alloy_type': '1100-H12'},
        ]

        for item_data in items_data:
            Item.objects.get_or_create(**item_data)

        self.stdout.write(self.style.SUCCESS('✓ Created sample items'))

        # Create anodising types
        anodising_data = [
            {'name': 'natural', 'base_rate': 100, 'description': 'Natural Anodising - Standard'},
            {'name': 'hard', 'base_rate': 150, 'description': 'Hard Anodising - Extra durable'},
            {'name': 'colour', 'base_rate': 120, 'description': 'Colour Anodising - With color'},
            {'name': 'type2', 'base_rate': 110, 'description': 'Type II - Standard protection'},
            {'name': 'type3', 'base_rate': 160, 'description': 'Type III - Maximum protection'},
        ]

        for anodising in anodising_data:
            AnodisingType.objects.get_or_create(**anodising)

        self.stdout.write(self.style.SUCCESS('✓ Created sample anodising types'))

        # Create thickness levels
        thickness_data = [
            {'micron': 10, 'multiplier': 1.0, 'description': 'Thin coating'},
            {'micron': 15, 'multiplier': 1.2, 'description': 'Standard coating'},
            {'micron': 20, 'multiplier': 1.4, 'description': 'Medium coating'},
            {'micron': 25, 'multiplier': 1.6, 'description': 'Thick coating'},
            {'micron': 30, 'multiplier': 1.8, 'description': 'Extra thick coating'},
        ]

        for thickness in thickness_data:
            Thickness.objects.get_or_create(**thickness)

        self.stdout.write(self.style.SUCCESS('✓ Created sample thickness levels'))

        # Create colors
        color_data = [
            {'name': 'silver', 'rate': 50, 'description': 'Silver metallic finish'},
            {'name': 'black', 'rate': 75, 'description': 'Black anodized'},
            {'name': 'gold', 'rate': 100, 'description': 'Gold anodized'},
            {'name': 'bronze', 'rate': 85, 'description': 'Bronze anodized'},
            {'name': 'matte', 'rate': 60, 'description': 'Matte finish'},
            {'name': 'gloss', 'rate': 55, 'description': 'Glossy finish'},
            {'name': 'clear', 'rate': 40, 'description': 'Clear coating'},
        ]

        for color in color_data:
            Color.objects.get_or_create(**color)

        self.stdout.write(self.style.SUCCESS('✓ Created sample colors'))

        # Create process charges
        process_data = [
            {'name': 'cleaning', 'rate': 25, 'is_per_area': True, 'description': 'Pre-anodizing cleaning'},
            {'name': 'etching', 'rate': 35, 'is_per_area': True, 'description': 'Chemical etching'},
            {'name': 'polishing', 'rate': 50, 'is_per_area': True, 'description': 'Polishing'},
            {'name': 'sealing', 'rate': 20, 'is_per_area': True, 'description': 'Sealing process'},
            {'name': 'brushing', 'rate': 30, 'is_per_area': True, 'description': 'Brushed finish'},
            {'name': 'other', 'rate': 100, 'is_per_area': False, 'description': 'Other charges'},
        ]

        for process in process_data:
            ProcessCharge.objects.get_or_create(**process)

        self.stdout.write(self.style.SUCCESS('✓ Created sample process charges'))

        self.stdout.write(self.style.SUCCESS('\n✅ Sample data loaded successfully!'))
        self.stdout.write(self.style.WARNING('\nNext steps:'))
        self.stdout.write('1. Create a superuser: python manage.py createsuperuser')
        self.stdout.write('2. Start development server: python manage.py runserver')
        self.stdout.write('3. Visit admin panel: http://localhost:8000/admin')
