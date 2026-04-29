from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

# Create router and register viewsets
router = DefaultRouter()
router.register(r'customers', views.CustomerViewSet, basename='customer')
router.register(r'items', views.ItemViewSet, basename='item')
router.register(r'anodising-types', views.AnodisingTypeViewSet, basename='anodising-type')
router.register(r'thickness', views.ThicknessViewSet, basename='thickness')
router.register(r'colors', views.ColorViewSet, basename='color')
router.register(r'process-charges', views.ProcessChargeViewSet, basename='process-charge')
router.register(r'jobs', views.JobViewSet, basename='job')
router.register(r'job-items', views.JobItemViewSet, basename='job-item')
router.register(r'invoices', views.InvoiceViewSet, basename='invoice')

# Frontend HTML Views
urlpatterns = [
    path('', views.DashboardView.as_view(), name='dashboard'),
    path('customers/new/', views.AddCustomerView.as_view(), name='add_customer'),
    path('billing/', views.BillingFormView.as_view(), name='billing_form'),
    path('jobs/', views.JobListView.as_view(), name='job_list'),
    path('jobs/<int:job_id>/', views.JobDetailView.as_view(), name='job_detail'),
    # AJAX Endpoints
    path('api/get-customer-details/', views.get_customer_details, name='get_customer_details'),
    path('api/get-anodising-details/', views.get_anodising_details, name='get_anodising_details'),
    path('api/get-thickness-details/', views.get_thickness_details, name='get_thickness_details'),
    path('api/get-color-details/', views.get_color_details, name='get_color_details'),
    path('api/calculate-cost/', views.calculate_cost, name='calculate_cost'),
    path('api/get-all-data/', views.get_all_data, name='get_all_data'),
    path('api/invoices/<int:invoice_id>/prompt/', views.get_invoice_prompt, name='invoice_prompt'),
    path('api/invoices/<int:invoice_id>/whatsapp/', views.get_whatsapp_redirect, name='invoice_whatsapp'),
    path('api/dashboard-chatbot/', views.dashboard_chatbot, name='dashboard_chatbot'),
    # API Router
    path('api/', include(router.urls)),
]
