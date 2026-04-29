from django.contrib import admin
from django.utils.html import format_html
from .models import (
    Customer, Item, AnodisingType, Thickness, Color, ProcessCharge,
    Job, JobItem, Invoice
)


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ['name', 'phone', 'email', 'gst_number', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'phone', 'email', 'gst_number']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'phone', 'email')
        }),
        ('Address & Tax', {
            'fields': ('address', 'gst_number')
        }),
        ('Status', {
            'fields': ('is_active',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Item)
class ItemAdmin(admin.ModelAdmin):
    list_display = ['name', 'alloy_type', 'unit', 'is_active', 'created_at']
    list_filter = ['unit', 'is_active', 'created_at']
    search_fields = ['name', 'alloy_type']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Item Details', {
            'fields': ('name', 'alloy_type', 'unit', 'description')
        }),
        ('Status', {
            'fields': ('is_active',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(AnodisingType)
class AnodisingTypeAdmin(admin.ModelAdmin):
    list_display = ['name', 'base_rate_display', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'description']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Anodising Details', {
            'fields': ('name', 'base_rate', 'description')
        }),
        ('Status', {
            'fields': ('is_active',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def base_rate_display(self, obj):
        return f"₹{obj.base_rate}/sq.ft"
    base_rate_display.short_description = 'Base Rate'


@admin.register(Thickness)
class ThicknessAdmin(admin.ModelAdmin):
    list_display = ['micron_display', 'multiplier', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    readonly_fields = ['created_at', 'updated_at']
    ordering = ['micron']
    
    fieldsets = (
        ('Thickness Details', {
            'fields': ('micron', 'multiplier', 'description')
        }),
        ('Status', {
            'fields': ('is_active',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def micron_display(self, obj):
        return f"{obj.micron}µ"
    micron_display.short_description = 'Micron'


@admin.register(Color)
class ColorAdmin(admin.ModelAdmin):
    list_display = ['name', 'rate_display', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'description']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Color Details', {
            'fields': ('name', 'rate', 'description')
        }),
        ('Status', {
            'fields': ('is_active',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def rate_display(self, obj):
        return f"₹{obj.rate}/sq.ft"
    rate_display.short_description = 'Rate'


@admin.register(ProcessCharge)
class ProcessChargeAdmin(admin.ModelAdmin):
    list_display = ['name', 'rate_display', 'charge_type_display', 'is_active', 'created_at']
    list_filter = ['is_per_area', 'is_active', 'created_at']
    search_fields = ['name', 'description']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Process Details', {
            'fields': ('name', 'rate', 'is_per_area', 'description')
        }),
        ('Status', {
            'fields': ('is_active',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def rate_display(self, obj):
        charge_type = "per sq.ft" if obj.is_per_area else "Fixed"
        return f"₹{obj.rate} ({charge_type})"
    rate_display.short_description = 'Rate'
    
    def charge_type_display(self, obj):
        return "Per Area" if obj.is_per_area else "Fixed"
    charge_type_display.short_description = 'Type'


class JobItemInline(admin.TabularInline):
    model = JobItem
    extra = 1
    fields = ['item', 'shape', 'length', 'width', 'quantity', 'anodising_type', 'thickness', 'color', 'total_cost']
    readonly_fields = ['total_cost']


@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display = ['job_number_display', 'customer', 'status_display', 'date', 'total_cost_display', 'created_at']
    list_filter = ['status', 'date', 'created_at']
    search_fields = ['job_number', 'customer__name']
    readonly_fields = ['created_at', 'updated_at', 'total_area_display', 'total_cost_display']
    inlines = [JobItemInline]
    
    fieldsets = (
        ('Job Information', {
            'fields': ('job_number', 'customer', 'status', 'date', 'due_date', 'description')
        }),
        ('Summary', {
            'fields': ('total_area_display', 'total_cost_display'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def job_number_display(self, obj):
        return obj.job_number or f"Job-{obj.id}"
    job_number_display.short_description = 'Job #'
    
    def status_display(self, obj):
        colors = {
            'draft': '#808080',
            'confirmed': '#4169E1',
            'in_progress': '#FF8C00',
            'completed': '#32CD32',
            'invoiced': '#228B22',
            'cancelled': '#DC143C',
        }
        return format_html(
            '<span style="color: {};">{}</span>',
            colors.get(obj.status, '#000'),
            obj.get_status_display()
        )
    status_display.short_description = 'Status'
    
    def total_area_display(self, obj):
        return f"{obj.get_total_area():.2f} sq.ft"
    total_area_display.short_description = 'Total Area'
    
    def total_cost_display(self, obj):
        return f"₹{obj.get_total_cost():.2f}"
    total_cost_display.short_description = 'Total Cost'


@admin.register(JobItem)
class JobItemAdmin(admin.ModelAdmin):
    list_display = ['job', 'item', 'shape', 'area_display', 'total_cost_display', 'created_at']
    list_filter = ['shape', 'created_at']
    search_fields = ['job__job_number', 'item__name']
    readonly_fields = ['area', 'base_cost', 'thickness_cost', 'color_cost', 'process_cost', 'total_cost', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Job & Item', {
            'fields': ('job', 'item', 'shape')
        }),
        ('Dimensions', {
            'fields': ('length', 'width', 'height', 'quantity')
        }),
        ('Anodising Details', {
            'fields': ('anodising_type', 'thickness', 'color', 'processes')
        }),
        ('Costs', {
            'fields': ('area', 'base_cost', 'thickness_cost', 'color_cost', 'process_cost', 'total_cost'),
            'classes': ('collapse',)
        }),
        ('Additional', {
            'fields': ('notes',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def area_display(self, obj):
        return f"{obj.area:.2f} sq.ft" if obj.area else "-"
    area_display.short_description = 'Area'
    
    def total_cost_display(self, obj):
        return f"₹{obj.total_cost:.2f}" if obj.total_cost else "-"
    total_cost_display.short_description = 'Total Cost'


@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = ['invoice_number', 'job_link', 'customer_name', 'status_display', 'total_display', 'issue_date']
    list_filter = ['status', 'issue_date']
    search_fields = ['invoice_number', 'job__customer__name', 'job__job_number']
    readonly_fields = ['invoice_number', 'gst_amount', 'issue_date', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Invoice Information', {
            'fields': ('invoice_number', 'job', 'status', 'issue_date', 'due_date', 'paid_date')
        }),
        ('Billing', {
            'fields': ('subtotal', 'gst_percent', 'gst_amount', 'discount_amount', 'total')
        }),
        ('Additional', {
            'fields': ('notes',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def job_link(self, obj):
        return obj.job.job_number or f"Job-{obj.job.id}"
    job_link.short_description = 'Job'
    
    def customer_name(self, obj):
        return obj.job.customer.name
    customer_name.short_description = 'Customer'
    
    def status_display(self, obj):
        colors = {
            'draft': '#808080',
            'issued': '#4169E1',
            'paid': '#32CD32',
            'cancelled': '#DC143C',
        }
        return format_html(
            '<span style="color: {};">{}</span>',
            colors.get(obj.status, '#000'),
            obj.get_status_display()
        )
    status_display.short_description = 'Status'
    
    def total_display(self, obj):
        return f"₹{obj.total:.2f}"
    total_display.short_description = 'Total'
