import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'anodising_config.settings')
django.setup()

from billing.models import (
    Customer, Item, AnodisingType, Thickness, Color, ProcessCharge, Job, JobItem, Invoice
)

# Example: Create a complete job with items and invoice

# 1. Get or create customer
customer, _ = Customer.objects.get_or_create(
    name="Sample Customer",
    defaults={
        'phone': '9876543210',
        'email': 'sample@company.com',
        'gst_number': 'GST123456'
    }
)
print(f"✓ Customer: {customer}")

# 2. Get master data
item = Item.objects.first()
anodising_type = AnodisingType.objects.filter(name='natural').first()
thickness = Thickness.objects.filter(micron=15).first()
color = Color.objects.filter(name='silver').first()
process = ProcessCharge.objects.filter(name='cleaning').first()

print(f"✓ Item: {item}")
print(f"✓ Anodising Type: {anodising_type}")
print(f"✓ Thickness: {thickness}")
print(f"✓ Color: {color}")

# 3. Create a job
job = Job.objects.create(
    customer=customer,
    job_number='DEMO-001',
    description='Demo Job for Testing'
)
print(f"✓ Job created: {job}")

# 4. Add items to job
job_item = JobItem.objects.create(
    job=job,
    item=item,
    shape='sheet',
    length=100,
    width=50,
    quantity=10,
    anodising_type=anodising_type,
    thickness=thickness,
    color=color
)

if process:
    job_item.processes.add(process)

print(f"✓ Job Item created:")
print(f"  - Area: {job_item.area} sq.ft")
print(f"  - Total Cost: ₹{job_item.total_cost}")

# 5. Mark job as completed
job.status = 'completed'
job.save()
print(f"✓ Job marked as completed")

# 6. Generate invoice
if not Invoice.objects.filter(job=job).exists():
    invoice = Invoice.objects.create(
        job=job,
        subtotal=job.get_total_cost(),
        gst_percent=18
    )
    print(f"✓ Invoice generated: {invoice.invoice_number}")
    print(f"  - Subtotal: ₹{invoice.subtotal}")
    print(f"  - GST (18%): ₹{invoice.gst_amount}")
    print(f"  - Total: ₹{invoice.total}")
else:
    print("✓ Invoice already exists for this job")

print("\n✅ Demo completed successfully!")
