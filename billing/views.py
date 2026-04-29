from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Q, Sum, Count
from django.shortcuts import get_object_or_404
from django.http import HttpResponse, FileResponse
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from io import BytesIO
from datetime import datetime
from urllib.parse import quote
from .models import (
    Customer, Item, AnodisingType, Thickness, Color, ProcessCharge,
    Job, JobItem, Invoice
)
from .serializers import (
    CustomerSerializer, ItemSerializer, AnodisingTypeSerializer,
    ThicknessSerializer, ColorSerializer, ProcessChargeSerializer,
    JobSerializer, JobCreateUpdateSerializer, JobItemSerializer, InvoiceSerializer
)


class CustomerViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Customer management
    """
    queryset = Customer.objects.filter(is_active=True).order_by('-created_at')
    serializer_class = CustomerSerializer
    search_fields = ['name', 'phone', 'email', 'gst_number']
    ordering_fields = ['name', 'created_at']

    @action(detail=False, methods=['get'])
    def active_only(self, request):
        """Get only active customers"""
        customers = self.queryset.all()
        serializer = self.get_serializer(customers, many=True)
        return Response(serializer.data)


class ItemViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Item/Material management
    """
    queryset = Item.objects.filter(is_active=True).order_by('name')
    serializer_class = ItemSerializer
    search_fields = ['name', 'alloy_type', 'unit']
    ordering_fields = ['name', 'unit', 'created_at']


class AnodisingTypeViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Anodising Type management
    """
    queryset = AnodisingType.objects.filter(is_active=True).order_by('name')
    serializer_class = AnodisingTypeSerializer
    search_fields = ['name', 'description']
    ordering_fields = ['name', 'base_rate', 'created_at']


class ThicknessViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Thickness levels management
    """
    queryset = Thickness.objects.filter(is_active=True).order_by('micron')
    serializer_class = ThicknessSerializer
    ordering_fields = ['micron', 'multiplier', 'created_at']


class ColorViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Color/Finish management
    """
    queryset = Color.objects.filter(is_active=True).order_by('name')
    serializer_class = ColorSerializer
    search_fields = ['name', 'description']
    ordering_fields = ['name', 'rate', 'created_at']


class ProcessChargeViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Process Charge management
    """
    queryset = ProcessCharge.objects.filter(is_active=True).order_by('name')
    serializer_class = ProcessChargeSerializer
    search_fields = ['name', 'description']
    ordering_fields = ['name', 'rate', 'created_at']


class JobItemViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Job Items
    """
    queryset = JobItem.objects.all().select_related('job', 'item', 'anodising_type', 'thickness', 'color')
    serializer_class = JobItemSerializer

    @action(detail=False, methods=['post'])
    def bulk_create(self, request):
        """Create multiple job items at once"""
        items_data = request.data.get('items', [])
        created_items = []
        
        for item_data in items_data:
            serializer = self.get_serializer(data=item_data)
            if serializer.is_valid():
                serializer.save()
                created_items.append(serializer.data)
            else:
                return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        return Response(created_items, status=status.HTTP_201_CREATED)


class JobViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Job management with comprehensive billing functionality
    """
    queryset = Job.objects.all().select_related('customer').prefetch_related('items')
    search_fields = ['job_number', 'customer__name']
    ordering_fields = ['date', 'created_at', 'status']
    ordering = ['-created_at']

    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return JobCreateUpdateSerializer
        return JobSerializer

    @action(detail=False, methods=['get'])
    def summary(self, request):
        """Get summary statistics for all jobs"""
        total_jobs = self.queryset.count()
        total_value = sum([job.get_total_cost() for job in self.queryset])
        jobs_by_status = dict(Job.objects.values('status').annotate(count=Count('id')))
        
        return Response({
            'total_jobs': total_jobs,
            'total_value': total_value,
            'by_status': jobs_by_status
        })

    @action(detail=False, methods=['get'])
    def pending(self, request):
        """Get all pending jobs (not completed or invoiced)"""
        pending_jobs = self.queryset.exclude(status__in=['completed', 'invoiced', 'cancelled'])
        serializer = self.get_serializer(pending_jobs, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def by_customer(self, request):
        """Get jobs by specific customer"""
        customer_id = request.query_params.get('customer_id')
        if not customer_id:
            return Response({'error': 'customer_id is required'}, status=status.HTTP_400_BAD_REQUEST)
        
        jobs = self.queryset.filter(customer_id=customer_id)
        serializer = self.get_serializer(jobs, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['get'])
    def detailed(self, request, pk=None):
        """Get detailed job information including all items and calculations"""
        job = self.get_object()
        serializer = JobSerializer(job)
        
        items_detail = []
        for item in job.items.all():
            item_data = {
                'id': item.id,
                'item': item.item.name,
                'shape': item.shape,
                'dimensions': f"{item.length} × {item.width}" + (f" × {item.height}" if item.height else ""),
                'quantity': item.quantity,
                'area': item.area,
                'anodising_type': item.anodising_type.get_name_display() if item.anodising_type else None,
                'thickness': f"{item.thickness.micron}µ" if item.thickness else None,
                'color': item.color.get_name_display() if item.color else None,
                'costs': {
                    'base': item.base_cost,
                    'thickness': item.thickness_cost,
                    'color': item.color_cost,
                    'process': item.process_cost,
                    'total': item.total_cost
                }
            }
            items_detail.append(item_data)
        
        response_data = serializer.data
        response_data['items_detail'] = items_detail
        
        return Response(response_data)

    @action(detail=True, methods=['post'])
    def add_item(self, request, pk=None):
        """Add an item to a job"""
        job = self.get_object()
        item_data = request.data
        item_data['job'] = job.id
        
        serializer = JobItemSerializer(data=item_data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=['post'])
    def calculate(self, request, pk=None):
        """Recalculate costs for all items in job"""
        job = self.get_object()
        
        for item in job.items.all():
            item.save()  # This triggers calculate_costs()
        
        total_area = job.get_total_area()
        total_cost = job.get_total_cost()
        
        return Response({
            'job_id': job.id,
            'total_area': total_area,
            'total_cost': total_cost,
            'item_count': job.items.count(),
            'message': 'Costs recalculated successfully'
        })

    @action(detail=True, methods=['post'])
    def mark_completed(self, request, pk=None):
        """Mark job as completed"""
        job = self.get_object()
        job.status = 'completed'
        job.save()
        
        return Response({
            'job_id': job.id,
            'status': job.status,
            'message': 'Job marked as completed'
        })

    @action(detail=True, methods=['post'])
    def generate_invoice(self, request, pk=None):
        """Generate invoice for completed job"""
        job = self.get_object()
        
        if Invoice.objects.filter(job=job).exists():
            return Response(
                {'error': 'Invoice already exists for this job'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        if job.items.count() == 0:
            return Response(
                {'error': 'Cannot generate invoice for job without items'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        subtotal = job.get_total_cost()
        gst_percent = job.customer.gst_number and 18 or 0
        
        invoice = Invoice.objects.create(
            job=job,
            subtotal=subtotal,
            gst_percent=gst_percent
        )
        
        serializer = InvoiceSerializer(invoice)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class InvoiceViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Invoice management
    """
    queryset = Invoice.objects.all().select_related('job', 'job__customer')
    serializer_class = InvoiceSerializer
    search_fields = ['invoice_number', 'job__customer__name', 'job__job_number']
    ordering_fields = ['issue_date', 'total', 'status', 'created_at']
    ordering = ['-issue_date']

    @action(detail=False, methods=['get'])
    def pending(self, request):
        """Get all pending invoices (not paid)"""
        pending = self.queryset.exclude(status__in=['paid', 'cancelled'])
        serializer = self.get_serializer(pending, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def by_customer(self, request):
        """Get invoices for specific customer"""
        customer_id = request.query_params.get('customer_id')
        if not customer_id:
            return Response({'error': 'customer_id is required'}, status=status.HTTP_400_BAD_REQUEST)
        
        invoices = self.queryset.filter(job__customer_id=customer_id)
        serializer = self.get_serializer(invoices, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def mark_paid(self, request, pk=None):
        """Mark invoice as paid"""
        invoice = self.get_object()
        from datetime import date
        
        invoice.status = 'paid'
        invoice.paid_date = date.today()
        invoice.save()
        
        return Response({
            'invoice_id': invoice.id,
            'status': invoice.status,
            'paid_date': invoice.paid_date,
            'message': 'Invoice marked as paid'
        })

    @action(detail=True, methods=['get'])
    def export_pdf(self, request, pk=None):
        """Export invoice as PDF"""
        invoice = self.get_object()
        
        try:
            # Create PDF
            buffer = BytesIO()
            doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=0.5*inch, bottomMargin=0.5*inch)
            elements = []
            
            # Styles
            styles = getSampleStyleSheet()
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=24,
                textColor=colors.HexColor('#d4af37'),
                spaceAfter=10,
                alignment=1
            )
            
            # Header
            header_data = [
                [Paragraph('<b>🏆 JAI MATHA DI (JMD) 🏆</b>', title_style)],
                [Paragraph('Anodising Billing System', styles['Normal'])],
            ]
            header_table = Table(header_data, colWidths=[7*inch])
            header_table.setStyle(TableStyle([
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 20),
                ('LINEBELOW', (0, -1), (-1, -1), 2, colors.HexColor('#d4af37')),
            ]))
            elements.append(header_table)
            elements.append(Spacer(1, 0.3*inch))
            
            # Invoice details
            invoice_info = [
                ['Invoice Number', 'Date', 'Status'],
                [invoice.invoice_number, invoice.issue_date.strftime('%d/%m/%Y'), invoice.get_status_display()],
            ]
            
            info_table = Table(invoice_info, colWidths=[2.3*inch, 2.3*inch, 2.4*inch])
            info_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#333')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.HexColor('#d4af37')),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 11),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ]))
            elements.append(info_table)
            elements.append(Spacer(1, 0.3*inch))
            
            # Customer info
            customer_info = [
                ['<b>Customer Details</b>', '<b>Bill Details</b>'],
                [f"Name: {invoice.job.customer.name}\nPhone: {invoice.job.customer.phone}\nGST: {invoice.job.customer.gst_number or 'N/A'}",
                 f"Bill ID: {invoice.job.job_number or invoice.job.id}\nDate: {invoice.issue_date.strftime('%d/%m/%Y')}\nDue: {invoice.due_date.strftime('%d/%m/%Y') if invoice.due_date else 'N/A'}"],
            ]
            
            cust_table = Table(customer_info, colWidths=[3.5*inch, 3.5*inch])
            cust_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#333')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('ALIGN', (0, 0), (-1, 0), 'LEFT'),
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.lightgrey),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('TOPPADDING', (0, 1), (-1, 1), 10),
            ]))
            elements.append(cust_table)
            elements.append(Spacer(1, 0.3*inch))
            
            # Items table
            items_data = [['Material', 'Area (sq.ft)', 'Rate', 'Amount']]
            for item in invoice.job.items.all():
                items_data.append([
                    item.item.name,
                    f"{item.area:.2f}" if item.area else "-",
                    f"₹{item.anodising_type.base_rate}" if item.anodising_type else "-",
                    f"₹{item.total_cost:.2f}" if item.total_cost else "-"
                ])
            
            items_table = Table(items_data, colWidths=[2.5*inch, 1.5*inch, 1.5*inch, 1.5*inch])
            items_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#333')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.HexColor('#d4af37')),
                ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.white),
                ('ALIGN', (0, 1), (-1, -1), 'CENTER'),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
            ]))
            elements.append(items_table)
            elements.append(Spacer(1, 0.2*inch))
            
            # Totals
            gst_amount = invoice.subtotal * (invoice.gst_percent / 100)
            totals_data = [
                ['Subtotal', f"₹{invoice.subtotal:.2f}"],
                ['GST ({:.0f}%)'.format(invoice.gst_percent), f"₹{gst_amount:.2f}"],
                ['Final Amount', f"₹{invoice.total:.2f}"],
            ]
            
            totals_table = Table(totals_data, colWidths=[5.5*inch, 1.5*inch])
            totals_table.setStyle(TableStyle([
                ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
                ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
                ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 1), 10),
                ('FONTSIZE', (0, 2), (-1, 2), 12),
                ('BACKGROUND', (0, 2), (-1, 2), colors.HexColor('#d4af37')),
                ('TEXTCOLOR', (0, 2), (-1, 2), colors.black),
                ('GRID', (0, 0), (-1, -1), 1, colors.grey),
                ('TOPPADDING', (0, 0), (-1, -1), 8),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ]))
            elements.append(totals_table)
            elements.append(Spacer(1, 0.3*inch))
            
            # Footer
            footer_text = "This is a computer-generated bill and does not require a signature."
            elements.append(Paragraph(footer_text, styles['Normal']))
            elements.append(Spacer(1, 0.1*inch))
            elements.append(Paragraph('Jai Matha Di (JMD) - Anodising Billing System | © 2024-2026', styles['Normal']))
            
            # Build PDF
            doc.build(elements)
            buffer.seek(0)
            
            response = HttpResponse(buffer.getvalue(), content_type='application/pdf')
            response['Content-Disposition'] = f'attachment; filename="JAI_MA_BILL_{invoice.invoice_number}.pdf"'
            return response
            
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


# ============ Frontend HTML Views ============

from django.shortcuts import render, redirect
from django.views import View
from django.views.decorators.http import require_http_methods
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
import json

class DashboardView(View):
    """Display main dashboard"""
    def get(self, request):
        context = {
            'total_jobs': Job.objects.count(),
            'total_customers': Customer.objects.count(),
            'pending_jobs': Job.objects.filter(status='pending').count(),
            'pending_invoices': Invoice.objects.filter(status__in=['draft', 'issued']).count(),
        }
        return render(request, 'dashboard.html', context)


class BillingFormView(View):
    """Display billing form for creating jobs and generating bills"""
    def get(self, request):
        customers = Customer.objects.filter(is_active=True)
        items = Item.objects.filter(is_active=True)
        anodising_types = AnodisingType.objects.filter(is_active=True)
        thickness_levels = Thickness.objects.filter(is_active=True)
        colors = Color.objects.filter(is_active=True)
        process_charges = ProcessCharge.objects.filter(is_active=True)
        
        context = {
            'customers': customers,
            'items': items,
            'anodising_types': anodising_types,
            'thickness_levels': thickness_levels,
            'colors': colors,
            'process_charges': process_charges,
        }
        return render(request, 'billing_form_new.html', context)


class JobListView(View):
    """Display list of all jobs"""
    def get(self, request):
        jobs = Job.objects.select_related('customer').order_by('-created_at')
        context = {'jobs': jobs}
        return render(request, 'job_list.html', context)


class JobDetailView(View):
    """Display detailed view of a job"""
    def get(self, request, job_id):
        job = get_object_or_404(Job, id=job_id)
        context = {'job': job}
        return render(request, 'job_detail.html', context)


class AddCustomerView(View):
    """Display and handle new customer creation form."""
    def get(self, request):
        return render(request, 'add_customer.html', {'success': request.GET.get('success') == '1'})

    def post(self, request):
        name = (request.POST.get('name') or '').strip()
        phone = (request.POST.get('phone') or '').strip()
        email = (request.POST.get('email') or '').strip()
        gst_number = (request.POST.get('gst_number') or '').strip()
        address = (request.POST.get('address') or '').strip()

        if not name:
            return render(request, 'add_customer.html', {
                'error': 'Customer name is required.',
                'form': {
                    'name': name,
                    'phone': phone,
                    'email': email,
                    'gst_number': gst_number,
                    'address': address,
                }
            })

        Customer.objects.create(
            name=name,
            phone=phone,
            email=email,
            gst_number=gst_number or None,
            address=address,
            is_active=True,
        )
        return redirect('/customers/new/?success=1')


@require_http_methods(["GET"])
def get_customer_details(request):
    """AJAX endpoint to get customer details"""
    customer_id = request.GET.get('customer_id')
    try:
        customer = Customer.objects.get(id=customer_id, is_active=True)
        return JsonResponse({
            'id': customer.id,
            'name': customer.name,
            'phone': customer.phone,
            'email': customer.email,
            'gst_number': customer.gst_number,
            'address': customer.address,
        })
    except Customer.DoesNotExist:
        return JsonResponse({'error': 'Customer not found'}, status=404)


@require_http_methods(["GET"])
def get_anodising_details(request):
    """AJAX endpoint to get anodising type details"""
    anodising_id = request.GET.get('anodising_id')
    try:
        anodising = AnodisingType.objects.get(id=anodising_id, is_active=True)
        return JsonResponse({
            'id': anodising.id,
            'name': anodising.get_name_display(),
            'base_rate': float(anodising.base_rate),
            'description': anodising.description,
        })
    except AnodisingType.DoesNotExist:
        return JsonResponse({'error': 'Anodising type not found'}, status=404)


@require_http_methods(["GET"])
def get_thickness_details(request):
    """AJAX endpoint to get thickness details"""
    thickness_id = request.GET.get('thickness_id')
    try:
        thickness = Thickness.objects.get(id=thickness_id, is_active=True)
        return JsonResponse({
            'id': thickness.id,
            'micron': thickness.micron,
            'multiplier': float(thickness.multiplier),
        })
    except Thickness.DoesNotExist:
        return JsonResponse({'error': 'Thickness not found'}, status=404)


@require_http_methods(["GET"])
def get_color_details(request):
    """AJAX endpoint to get color details"""
    color_id = request.GET.get('color_id')
    try:
        color = Color.objects.get(id=color_id, is_active=True)
        return JsonResponse({
            'id': color.id,
            'name': color.get_name_display(),
            'rate': float(color.rate),
        })
    except Color.DoesNotExist:
        return JsonResponse({'error': 'Color not found'}, status=404)


@require_http_methods(["POST"])
def calculate_cost(request):
    """AJAX endpoint to calculate costs for a job item"""
    import json
    try:
        data = json.loads(request.body)
        
        length = float(data.get('length', 0))
        width = float(data.get('width', 0))
        quantity = float(data.get('quantity', 1))
        
        # Calculate area (length * width * quantity)
        area = length * width * quantity
        
        # Get base cost from anodising type
        anodising_id = data.get('anodising_id')
        anodising = AnodisingType.objects.get(id=anodising_id, is_active=True)
        base_cost = float(anodising.base_rate) * area
        
        # Apply thickness multiplier
        thickness_id = data.get('thickness_id')
        thickness_multiplier = 1.0
        if thickness_id:
            thickness = Thickness.objects.get(id=thickness_id, is_active=True)
            thickness_multiplier = float(thickness.multiplier)
        
        thickness_cost = base_cost * (thickness_multiplier - 1)
        
        # Add color cost
        color_id = data.get('color_id')
        color_cost = 0
        if color_id:
            color = Color.objects.get(id=color_id, is_active=True)
            color_cost = float(color.rate) * area
        
        # Add process charges
        process_charges_ids = data.get('process_charges', [])
        process_cost = 0
        for pc_id in process_charges_ids:
            pc = ProcessCharge.objects.get(id=pc_id, is_active=True)
            process_cost += float(pc.rate)
        
        total_cost = base_cost + thickness_cost + color_cost + process_cost
        
        return JsonResponse({
            'area': round(area, 2),
            'base_cost': round(base_cost, 2),
            'thickness_cost': round(thickness_cost, 2),
            'color_cost': round(color_cost, 2),
            'process_cost': round(process_cost, 2),
            'total_cost': round(total_cost, 2),
        })
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)


@require_http_methods(["GET"])
def get_all_data(request):
    """AJAX endpoint to get all reference data"""
    return JsonResponse({
        'customers': list(Customer.objects.filter(is_active=True).values('id', 'name', 'phone', 'gst_number')),
        'items': list(Item.objects.filter(is_active=True).values('id', 'name', 'unit')),
        'anodising_types': list(AnodisingType.objects.filter(is_active=True).values('id', 'name', 'base_rate')),
        'thickness_levels': list(Thickness.objects.filter(is_active=True).values('id', 'micron', 'multiplier')),
        'colors': list(Color.objects.filter(is_active=True).values('id', 'name', 'rate')),
        'process_charges': list(ProcessCharge.objects.filter(is_active=True).values('id', 'name', 'rate', 'description')),
    })


@require_http_methods(["GET"])
def get_invoice_prompt(request, invoice_id):
    """Return a ready-to-use final bill prompt for messaging/automation."""
    invoice = get_object_or_404(Invoice.objects.select_related('job__customer').prefetch_related('job__items__item'), id=invoice_id)

    item_lines = []
    for index, item in enumerate(invoice.job.items.all(), start=1):
        item_lines.append(
            f"{index}. {item.item.name} | Area: {item.area or 0:.2f} sq.ft | Amount: INR {item.total_cost or 0:.2f}"
        )

    prompt_text = (
        "Generate the final customer bill message in clean professional English.\n\n"
        f"Invoice Number: {invoice.invoice_number}\n"
        f"Invoice Date: {invoice.issue_date.strftime('%d/%m/%Y')}\n"
        f"Customer Name: {invoice.job.customer.name}\n"
        f"Customer Phone: {invoice.job.customer.phone or 'N/A'}\n"
        f"Subtotal: INR {invoice.subtotal:.2f}\n"
        f"GST ({invoice.gst_percent:.0f}%): INR {invoice.gst_amount or 0:.2f}\n"
        f"Final Total: INR {invoice.total:.2f}\n"
        "Items:\n"
        + ("\n".join(item_lines) if item_lines else "No line items")
        + "\n\nTone: polite, concise, payment-ready."
    )

    return JsonResponse({"prompt": prompt_text})


@require_http_methods(["GET"])
def get_whatsapp_redirect(request, invoice_id):
    """Generate a WhatsApp redirect URL with invoice summary and PDF link."""
    invoice = get_object_or_404(Invoice.objects.select_related('job__customer'), id=invoice_id)
    customer_phone = ''.join(ch for ch in (invoice.job.customer.phone or '') if ch.isdigit())
    invoice_pdf_url = request.build_absolute_uri(f"/api/invoices/{invoice.id}/export_pdf/")
    prompt_url = request.build_absolute_uri(f"/api/invoices/{invoice.id}/prompt/")

    message = (
        f"Hello {invoice.job.customer.name}, your final bill is ready.\n"
        f"Invoice: {invoice.invoice_number}\n"
        f"Amount: INR {invoice.total:.2f}\n"
        f"Download PDF: {invoice_pdf_url}\n"
        f"Billing Prompt: {prompt_url}\n"
        "Thank you."
    )
    whatsapp_url = f"https://wa.me/{customer_phone}?text={quote(message)}" if customer_phone else f"https://wa.me/?text={quote(message)}"
    return JsonResponse({"whatsapp_url": whatsapp_url, "message": message})


@require_http_methods(["POST"])
def dashboard_chatbot(request):
    """Simple dashboard chatbot for automated quotation/billing queries."""
    try:
        payload = json.loads(request.body or "{}")
    except json.JSONDecodeError:
        return JsonResponse({"reply": "Please send a valid message."}, status=400)

    message = (payload.get("message") or "").strip()
    if not message:
        return JsonResponse({"reply": "Please type a query. Example: create quotation for Acme 25000"}, status=400)

    msg = message.lower()
    total_jobs = Job.objects.count()
    total_customers = Customer.objects.count()
    pending_jobs = Job.objects.exclude(status__in=['completed', 'invoiced', 'cancelled']).count()
    total_billing = sum((job.get_total_cost() for job in Job.objects.all()), 0)

    if "dashboard summary" in msg or "summary" in msg:
        reply = (
            f"Dashboard summary: {total_jobs} jobs, {total_customers} customers, "
            f"{pending_jobs} pending jobs, total billed INR {total_billing:.2f}."
        )
        return JsonResponse({"reply": reply})

    if "quotation" in msg or "quote" in msg:
        reply = (
            "Quotation template generated:\n"
            "Customer: <name>\n"
            "Scope: <work details>\n"
            "Estimated Amount: INR <amount>\n"
            "Validity: 7 days\n"
            "Reply with 'create bill for <customer> <amount>' to move forward."
        )
        return JsonResponse({"reply": reply})

    if "create bill" in msg or "final bill" in msg:
        reply = (
            "Final bill draft generated.\n"
            "Please verify customer, item list, tax, and amount before issuing invoice PDF."
        )
        return JsonResponse({"reply": reply})

    return JsonResponse({
        "reply": (
            "I can help with: dashboard summary, generate quotation text, and final bill draft. "
            "Try: 'dashboard summary' or 'create quotation for customer'."
        )
    })
