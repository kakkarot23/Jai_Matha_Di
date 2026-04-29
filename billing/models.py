from django.db import models
from django.core.validators import MinValueValidator
from datetime import datetime


class Customer(models.Model):
    """Customer/Client master data"""
    name = models.CharField(max_length=255)
    phone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    address = models.TextField(blank=True)
    gst_number = models.CharField(max_length=50, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = "Customers"

    def __str__(self):
        return self.name


class Item(models.Model):
    """Material/Item master data"""
    UNIT_CHOICES = [
        ('Nos', 'Nos (Numbers)'),
        ('Kg', 'Kg (Kilogram)'),
        ('Sq.ft', 'Sq.ft (Square Feet)'),
        ('Sq.m', 'Sq.m (Square Meter)'),
        ('Dm2', 'Dm² (Decimeter Squared)'),
    ]
    
    name = models.CharField(max_length=255)
    alloy_type = models.CharField(max_length=100, blank=True, null=True)
    unit = models.CharField(max_length=50, choices=UNIT_CHOICES)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['name']
        verbose_name_plural = "Items"

    def __str__(self):
        return f"{self.name} ({self.unit})"


class AnodisingType(models.Model):
    """Anodising type and base rates"""
    ANODISING_CHOICES = [
        ('natural', 'Natural Anodising'),
        ('hard', 'Hard Anodising'),
        ('colour', 'Colour Anodising'),
        ('type2', 'Type II'),
        ('type3', 'Type III'),
    ]
    
    name = models.CharField(max_length=100, choices=ANODISING_CHOICES)
    base_rate = models.FloatField(validators=[MinValueValidator(0)])  # per sq.ft
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['name']
        verbose_name_plural = "Anodising Types"
        unique_together = ('name',)

    def __str__(self):
        return f"{self.get_name_display()} - ₹{self.base_rate}/sq.ft"


class Thickness(models.Model):
    """Thickness (Microns) and rate multipliers"""
    micron = models.IntegerField(unique=True, validators=[MinValueValidator(1)])
    multiplier = models.FloatField(validators=[MinValueValidator(0)])
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['micron']
        verbose_name_plural = "Thickness Levels"

    def __str__(self):
        return f"{self.micron}µ (×{self.multiplier})"


class Color(models.Model):
    """Color/Finish options"""
    COLOR_CHOICES = [
        ('silver', 'Silver'),
        ('black', 'Black'),
        ('gold', 'Gold'),
        ('bronze', 'Bronze'),
        ('matte', 'Matte'),
        ('gloss', 'Gloss'),
        ('clear', 'Clear'),
    ]
    
    name = models.CharField(max_length=100, choices=COLOR_CHOICES)
    rate = models.FloatField(validators=[MinValueValidator(0)])  # per sq.ft
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['name']
        verbose_name_plural = "Colors"
        unique_together = ('name',)

    def __str__(self):
        return f"{self.get_name_display()} - ₹{self.rate}/sq.ft"


class ProcessCharge(models.Model):
    """Additional process charges"""
    CHARGE_TYPE_CHOICES = [
        ('cleaning', 'Cleaning'),
        ('etching', 'Etching'),
        ('polishing', 'Polishing'),
        ('sealing', 'Sealing'),
        ('brushing', 'Brushing'),
        ('other', 'Other'),
    ]
    
    name = models.CharField(max_length=100, choices=CHARGE_TYPE_CHOICES)
    rate = models.FloatField(validators=[MinValueValidator(0)])
    is_per_area = models.BooleanField(default=True)  # True = per sq.ft, False = fixed
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['name']
        verbose_name_plural = "Process Charges"
        unique_together = ('name',)

    def __str__(self):
        charge_type = "per sq.ft" if self.is_per_area else "Fixed"
        return f"{self.get_name_display()} - ₹{self.rate} ({charge_type})"


class Job(models.Model):
    """Job/Work order"""
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('confirmed', 'Confirmed'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('invoiced', 'Invoiced'),
        ('cancelled', 'Cancelled'),
    ]
    
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='jobs')
    job_number = models.CharField(max_length=50, unique=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    date = models.DateField(auto_now_add=True)
    due_date = models.DateField(null=True, blank=True)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = "Jobs"

    def __str__(self):
        return f"Job {self.job_number or self.id} - {self.customer.name}"

    def get_total_area(self):
        """Calculate total area for job"""
        total = 0
        for item in self.items.all():
            total += item.calculate_area()
        return total

    def get_total_cost(self):
        """Calculate total cost for job"""
        total = 0
        for item in self.items.all():
            total += item.total_cost or 0
        return total


class JobItem(models.Model):
    """Individual items in a job"""
    SHAPE_CHOICES = [
        ('sheet', 'Sheet'),
        ('profile', 'Profile/Extrusion'),
        ('round', 'Round'),
        ('square', 'Square'),
        ('custom', 'Custom'),
    ]
    
    job = models.ForeignKey(Job, related_name='items', on_delete=models.CASCADE)
    item = models.ForeignKey(Item, on_delete=models.CASCADE)
    
    # Dimensions
    shape = models.CharField(max_length=20, choices=SHAPE_CHOICES, default='sheet')
    length = models.FloatField(validators=[MinValueValidator(0)])
    width = models.FloatField(validators=[MinValueValidator(0)])
    height = models.FloatField(null=True, blank=True, validators=[MinValueValidator(0)])
    quantity = models.IntegerField(validators=[MinValueValidator(1)])
    
    # Anodising details
    anodising_type = models.ForeignKey(AnodisingType, on_delete=models.SET_NULL, null=True)
    thickness = models.ForeignKey(Thickness, on_delete=models.SET_NULL, null=True)
    color = models.ForeignKey(Color, on_delete=models.SET_NULL, null=True, blank=True)
    processes = models.ManyToManyField(ProcessCharge, blank=True)
    
    # Calculated fields
    area = models.FloatField(blank=True, null=True)
    base_cost = models.FloatField(blank=True, null=True)
    thickness_cost = models.FloatField(blank=True, null=True)
    color_cost = models.FloatField(blank=True, null=True)
    process_cost = models.FloatField(blank=True, null=True)
    total_cost = models.FloatField(blank=True, null=True)
    
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['job', 'id']
        verbose_name_plural = "Job Items"

    def __str__(self):
        return f"Job {self.job.id} - Item {self.item.name}"

    def calculate_area(self):
        """Calculate surface area based on shape"""
        if self.shape == 'sheet':
            return self.length * self.width * self.quantity
        elif self.shape in ['profile', 'round', 'square']:
            # For profiles/extrusions, typically length * perimeter/width
            return self.length * self.width * self.quantity
        else:
            return self.length * self.width * self.quantity

    def calculate_costs(self):
        """Calculate all cost components"""
        if not self.anodising_type or not self.thickness:
            return
        
        # Area calculation
        self.area = self.calculate_area()
        
        # Base cost
        self.base_cost = self.area * self.anodising_type.base_rate
        
        # Thickness adjustment
        self.thickness_cost = self.base_cost * self.thickness.multiplier
        
        # Color cost
        self.color_cost = (self.area * self.color.rate) if self.color else 0
        
        # Process charges
        self.process_cost = 0
        for process in self.processes.all():
            if process.is_per_area:
                self.process_cost += self.area * process.rate
            else:
                self.process_cost += process.rate
        
        # Total cost
        self.total_cost = self.thickness_cost + self.color_cost + self.process_cost

    def save(self, *args, **kwargs):
        self.calculate_costs()
        super().save(*args, **kwargs)


class Invoice(models.Model):
    """Invoice for completed jobs"""
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('issued', 'Issued'),
        ('paid', 'Paid'),
        ('cancelled', 'Cancelled'),
    ]
    
    job = models.OneToOneField(Job, on_delete=models.CASCADE, related_name='invoice')
    invoice_number = models.CharField(max_length=50, unique=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    
    # Costs
    subtotal = models.FloatField(validators=[MinValueValidator(0)])
    gst_percent = models.FloatField(default=18, validators=[MinValueValidator(0)])
    gst_amount = models.FloatField(blank=True, null=True)
    total = models.FloatField(validators=[MinValueValidator(0)])
    
    # Additional
    discount_amount = models.FloatField(default=0, validators=[MinValueValidator(0)])
    notes = models.TextField(blank=True)
    
    issue_date = models.DateField(auto_now_add=True)
    due_date = models.DateField(null=True, blank=True)
    paid_date = models.DateField(null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-issue_date']
        verbose_name_plural = "Invoices"

    def __str__(self):
        return f"Invoice {self.invoice_number} - {self.job.customer.name}"

    def calculate_total(self):
        """Calculate invoice total"""
        self.gst_amount = self.subtotal * (self.gst_percent / 100)
        self.total = self.subtotal + self.gst_amount - self.discount_amount

    def save(self, *args, **kwargs):
        if not self.invoice_number:
            self.invoice_number = f"INV-{datetime.now().strftime('%Y%m%d%H%M%S')}"
        self.calculate_total()
        super().save(*args, **kwargs)
