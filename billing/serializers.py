from rest_framework import serializers
from .models import (
    Customer, Item, AnodisingType, Thickness, Color, ProcessCharge,
    Job, JobItem, Invoice
)


class CustomerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Customer
        fields = ['id', 'name', 'phone', 'email', 'address', 'gst_number', 'is_active', 'created_at']
        read_only_fields = ['created_at']


class ItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = Item
        fields = ['id', 'name', 'alloy_type', 'unit', 'description', 'is_active', 'created_at']
        read_only_fields = ['created_at']


class AnodisingTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = AnodisingType
        fields = ['id', 'name', 'base_rate', 'description', 'is_active', 'created_at']
        read_only_fields = ['created_at']


class ThicknessSerializer(serializers.ModelSerializer):
    class Meta:
        model = Thickness
        fields = ['id', 'micron', 'multiplier', 'description', 'is_active', 'created_at']
        read_only_fields = ['created_at']


class ColorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Color
        fields = ['id', 'name', 'rate', 'description', 'is_active', 'created_at']
        read_only_fields = ['created_at']


class ProcessChargeSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProcessCharge
        fields = ['id', 'name', 'rate', 'is_per_area', 'description', 'is_active', 'created_at']
        read_only_fields = ['created_at']


class JobItemSerializer(serializers.ModelSerializer):
    item_name = serializers.CharField(source='item.name', read_only=True)
    anodising_type_name = serializers.CharField(source='anodising_type.get_name_display', read_only=True)
    thickness_value = serializers.SerializerMethodField()
    color_name = serializers.CharField(source='color.get_name_display', read_only=True, allow_null=True)
    processes_data = ProcessChargeSerializer(source='processes', many=True, read_only=True)
    
    class Meta:
        model = JobItem
        fields = [
            'id', 'job', 'item', 'item_name', 'shape', 'length', 'width', 'height',
            'quantity', 'anodising_type', 'anodising_type_name', 'thickness', 
            'thickness_value', 'color', 'color_name', 'processes', 'processes_data',
            'area', 'base_cost', 'thickness_cost', 'color_cost', 'process_cost', 
            'total_cost', 'notes', 'created_at'
        ]
        read_only_fields = ['area', 'base_cost', 'thickness_cost', 'color_cost', 'process_cost', 'total_cost', 'created_at']

    def get_thickness_value(self, obj):
        return f"{obj.thickness.micron}µ" if obj.thickness else None


class JobSerializer(serializers.ModelSerializer):
    customer_name = serializers.CharField(source='customer.name', read_only=True)
    items = JobItemSerializer(many=True, read_only=True)
    total_area = serializers.SerializerMethodField()
    total_cost = serializers.SerializerMethodField()
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    
    class Meta:
        model = Job
        fields = [
            'id', 'customer', 'customer_name', 'job_number', 'status', 'status_display',
            'date', 'due_date', 'description', 'items', 'total_area', 'total_cost',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['date', 'created_at', 'updated_at']

    def get_total_area(self, obj):
        return obj.get_total_area()

    def get_total_cost(self, obj):
        return obj.get_total_cost()

    def create(self, validated_data):
        job = Job.objects.create(**validated_data)
        return job


class JobCreateUpdateSerializer(serializers.ModelSerializer):
    """Serializer for creating/updating jobs with nested items"""
    items = JobItemSerializer(many=True, required=False)
    
    class Meta:
        model = Job
        fields = ['id', 'customer', 'job_number', 'status', 'due_date', 'description', 'items']

    def create(self, validated_data):
        items_data = self.context.get('items_data', [])
        job = Job.objects.create(**validated_data)
        
        for item_data in items_data:
            processes = item_data.pop('processes', [])
            job_item = JobItem.objects.create(job=job, **item_data)
            job_item.processes.set(processes)
        
        return job

    def update(self, instance, validated_data):
        instance.customer = validated_data.get('customer', instance.customer)
        instance.status = validated_data.get('status', instance.status)
        instance.due_date = validated_data.get('due_date', instance.due_date)
        instance.description = validated_data.get('description', instance.description)
        instance.save()
        return instance


class InvoiceSerializer(serializers.ModelSerializer):
    customer_name = serializers.CharField(source='job.customer.name', read_only=True)
    job_number = serializers.CharField(source='job.job_number', read_only=True)
    items = JobItemSerializer(source='job.items', many=True, read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    
    class Meta:
        model = Invoice
        fields = [
            'id', 'job', 'job_number', 'invoice_number', 'status', 'status_display',
            'customer_name', 'items', 'subtotal', 'gst_percent', 'gst_amount', 
            'discount_amount', 'total', 'notes', 'issue_date', 'due_date', 
            'paid_date', 'created_at'
        ]
        read_only_fields = ['invoice_number', 'gst_amount', 'issue_date', 'created_at']

    def create(self, validated_data):
        job = validated_data.get('job')
        subtotal = job.get_total_cost()
        validated_data['subtotal'] = subtotal
        return super().create(validated_data)
