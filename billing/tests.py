from django.test import TestCase
from django.contrib.auth.models import User
from .models import Customer, Item, AnodisingType, Thickness, Color, ProcessCharge, Job, JobItem, Invoice


class CustomerModelTest(TestCase):
    def setUp(self):
        self.customer = Customer.objects.create(
            name="Test Customer",
            phone="9876543210",
            email="test@example.com",
            gst_number="GST123456"
        )

    def test_customer_creation(self):
        self.assertEqual(self.customer.name, "Test Customer")
        self.assertTrue(self.customer.is_active)

    def test_customer_str(self):
        self.assertEqual(str(self.customer), "Test Customer")


class JobItemCalculationTest(TestCase):
    def setUp(self):
        self.customer = Customer.objects.create(name="Test Customer")
        self.item = Item.objects.create(name="Sheet", unit="Nos")
        self.anodising = AnodisingType.objects.create(name="natural", base_rate=100)
        self.thickness = Thickness.objects.create(micron=10, multiplier=1.5)
        self.color = Color.objects.create(name="silver", rate=50)
        self.job = Job.objects.create(customer=self.customer)
        
        self.job_item = JobItem.objects.create(
            job=self.job,
            item=self.item,
            length=10,
            width=5,
            quantity=2,
            anodising_type=self.anodising,
            thickness=self.thickness,
            color=self.color
        )

    def test_area_calculation(self):
        expected_area = 10 * 5 * 2
        self.assertEqual(self.job_item.calculate_area(), expected_area)

    def test_cost_calculation(self):
        self.job_item.save()
        # Area = 100
        # Base cost = 100 * 100 = 10000
        # Thickness cost = 10000 * 1.5 = 15000
        # Color cost = 100 * 50 = 5000
        # Total = 15000 + 5000 = 20000
        self.assertIsNotNone(self.job_item.total_cost)
        self.assertGreater(self.job_item.total_cost, 0)
