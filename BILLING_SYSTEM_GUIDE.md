# 🧾 Jai Matha Di (JMD) - Advanced Anodising Billing System

A professional Django-based quotation and billing system for aluminium anodising businesses.

---

## 📋 Table of Contents
1. [Features](#features)
2. [System Architecture](#system-architecture)
3. [Installation & Setup](#installation--setup)
4. [How to Use](#how-to-use)
5. [Billing Parameters](#billing-parameters)
6. [API Endpoints](#api-endpoints)
7. [Database Schema](#database-schema)
8. [Troubleshooting](#troubleshooting)

---

## ✨ Features

### 🎯 Core Functionality
- **Smart Quotation System**: Generate professional quotes with automatic calculations
- **Real-time Cost Calculation**: Instant preview of pricing based on surface area and parameters
- **Multi-level Pricing**: Base rate + thickness + color + process charges
- **PDF Invoice Generation**: Professional invoices with business branding
- **Customer Management**: Store and manage customer details with GST tracking
- **Job Tracking**: Complete job lifecycle from quote to invoice
- **GST Calculation**: Automatic 18% GST (configurable)

### 💰 Billing Features
- **Surface Area Calculation**: Auto-compute from dimensions (Length × Width)
- **Thickness-based Multipliers**: Different pricing for 5µ, 15µ, 25µ, 50µ, etc.
- **Color/Finish Add-ons**: Additional charges for custom colors
- **Process Charges**: Pre-treatment and post-treatment options
- **Wastage Factor**: Built-in wastage calculation (default 5%)
- **Transport Charges**: Optional pickup/delivery fees
- **Discount Management**: Apply percentage-based discounts

### 📊 Reporting & Analytics
- **Dashboard with Statistics**: Overview of jobs, customers, invoices
- **Job History**: Complete job records with cost breakdown
- **Invoice Management**: Track invoices by status (draft, issued, paid)
- **PDF Export**: Download invoices anytime

---

## 🏗️ System Architecture

```
Billing System
│
├── Database Layer (SQLite/PostgreSQL)
│   ├── Customers
│   ├── Items (Materials)
│   ├── AnodisingTypes
│   ├── Thickness Levels
│   ├── Colors/Finishes
│   ├── Process Charges
│   ├── Jobs
│   ├── Job Items (Line items)
│   └── Invoices
│
├── Backend (Django REST API)
│   ├── ViewSets (CRUD operations)
│   ├── Serializers (Data validation)
│   ├── Calculations (Pricing logic)
│   └── PDF Generation (ReportLab)
│
└── Frontend (HTML + Bootstrap5 + jQuery)
    ├── Dashboard
    ├── Billing Form
    ├── Job List
    ├── Job Details
    └── Real-time Calculations
```

---

## 🚀 Installation & Setup

### Prerequisites
- Python 3.8+
- Django 4.0+
- pip (Python package manager)

### Step 1: Install Dependencies
```bash
cd anodising_billing
pip install -r requirements.txt
```

### Step 2: Database Setup
```bash
# Create migrations
python manage.py makemigrations

# Apply migrations
python manage.py migrate

# Create superuser (optional)
python manage.py createsuperuser
```

### Step 3: Load Sample Data (Optional)
```bash
python manage.py load_sample_data
```

### Step 4: Run Development Server
```bash
python manage.py runserver
```

Visit: http://localhost:8000/

---

## 📱 How to Use

### Creating a Quote/Invoice

#### Step 1: Select Customer
1. Go to **Create Quote** page (`/billing/`)
2. Select customer from dropdown
3. Customer details (GST, email, phone) auto-populate

#### Step 2: Enter Job Details
- **Job Number**: Auto-generated (e.g., JOB-001)
- **Date**: Current date (editable)
- **Due Date**: Optional
- **Description**: Optional notes

#### Step 3: Add Items
Click **"Add New Item"** and fill:

| Field | Description | Example |
|-------|-------------|---------|
| Material/Part | Select from materials list | "6061 Aluminium Sheet" |
| Length | Length in feet | 10 |
| Width | Width in feet | 5 |
| Quantity | Number of pieces | 1 |
| Anodising Type | Type of anodising | "Hard Anodising" |
| Thickness | Microns (µ) | "25µ" |
| Color/Finish | Color option | "Black" |
| Process Charges | Additional processes | "Cleaning", "Polishing" |

**Area Calculation**: Length × Width × Quantity = Total Area

#### Step 4: Cost Calculation (Automatic)
```
Base Cost = Area × Anodising Rate
Thickness Cost = Base Cost × (Multiplier - 1)
Color Cost = Area × Color Rate
Process Cost = Sum of all process charges
Item Total = Base Cost + Thickness Cost + Color Cost + Process Cost
```

#### Step 5: Apply Options (Optional)
- **Discount**: % off (reduces subtotal)
- **Wastage Factor**: % addition (default 5%)
- **Transport/Handling**: Fixed amount

#### Step 6: Generate Invoice
- Click **"Save & Generate Invoice"**
- PDF invoice downloads automatically
- Invoice number is assigned (INV-YYYYMMDDHHMMSS)

---

## 💡 Billing Parameters

### Anodising Types & Rates
| Type | Rate (₹/sq.ft) | Use Case |
|------|---|---|
| Natural/Clear | 50-75 | Decorative finishes |
| Hard Anodising | 80-120 | Industrial/wear-resistant |
| Type II | 70-100 | Standard industrial |
| Type III | 100-150 | Heavy-duty applications |
| Colour Anodising | 75-150 | Decorative with color |

### Thickness Levels & Multipliers
| Microns (µ) | Multiplier | Category |
|---|---|---|
| 5-10 | 1.0 | Decorative |
| 15-25 | 1.2-1.3 | Standard |
| 25-50 | 1.4-1.6 | Industrial |
| >50 | 1.7+ | Heavy-duty |

### Color/Finish Charges (₹/sq.ft)
| Color | Rate | Type |
|-------|------|------|
| Silver/Natural | 0 | Base |
| Black | 5-8 | Premium |
| Gold | 8-10 | Premium |
| Bronze | 6-8 | Premium |

### Process Charges
| Process | Rate | Type |
|---------|------|------|
| Degreasing | 3-5 | Per sq.ft |
| Etching | 5-8 | Per sq.ft |
| Polishing | 8-10 | Per sq.ft |
| Sealing | 2-4 | Per sq.ft |
| Teflon Coating | 10-15 | Per sq.ft |

---

## 🔌 API Endpoints

### Jobs
```
GET    /api/jobs/                    - List all jobs
POST   /api/jobs/                    - Create new job
GET    /api/jobs/{id}/               - Get job details
PUT    /api/jobs/{id}/               - Update job
DELETE /api/jobs/{id}/               - Delete job
GET    /api/jobs/summary/            - Get statistics
GET    /api/jobs/pending/            - Get pending jobs
POST   /api/jobs/{id}/add_item/      - Add item to job
POST   /api/jobs/{id}/calculate/     - Recalculate costs
POST   /api/jobs/{id}/generate_invoice/ - Create invoice
```

### Customers
```
GET    /api/customers/               - List customers
POST   /api/customers/               - Create customer
GET    /api/customers/{id}/          - Get customer
PUT    /api/customers/{id}/          - Update customer
```

### Master Data
```
GET    /api/anodising-types/         - Anodising types
GET    /api/thickness/               - Thickness levels
GET    /api/colors/                  - Color/Finish options
GET    /api/process-charges/         - Process charges
GET    /api/items/                   - Materials list
```

### Invoices
```
GET    /api/invoices/                - List invoices
POST   /api/invoices/                - Create invoice
GET    /api/invoices/{id}/export_pdf/ - Download PDF
POST   /api/invoices/{id}/mark_paid/ - Mark as paid
```

### AJAX Endpoints
```
GET    /api/get-customer-details/    - Get customer by ID
GET    /api/get-anodising-details/   - Get anodising type details
GET    /api/get-thickness-details/   - Get thickness details
GET    /api/get-color-details/       - Get color details
POST   /api/calculate-cost/          - Calculate item cost
GET    /api/get-all-data/            - Get all reference data
```

---

## 🗄️ Database Schema

### Customers
```sql
id, name, phone, email, address, gst_number, is_active, created_at, updated_at
```

### Items (Materials)
```sql
id, name, alloy_type, unit, description, is_active, created_at
```

### AnodisingType
```sql
id, name (choice), base_rate, description, is_active, created_at
```

### Thickness
```sql
id, micron (unique), multiplier, description, is_active, created_at
```

### Color
```sql
id, name (choice), rate, description, is_active, created_at
```

### ProcessCharge
```sql
id, name (choice), rate, is_per_area, description, is_active, created_at
```

### Job
```sql
id, customer_id, job_number (unique), status, date, due_date, description, created_at, updated_at
```

### JobItem
```sql
id, job_id, item_id, shape, length, width, height, quantity,
anodising_type_id, thickness_id, color_id, area, base_cost,
thickness_cost, color_cost, process_cost, total_cost, notes, created_at
```

### Invoice
```sql
id, job_id (OneToOne), invoice_number (unique), status, subtotal, gst_percent,
gst_amount, discount_amount, total, notes, issue_date, due_date, paid_date, created_at
```

---

## 🐛 Troubleshooting

### Issue: Calculations not showing
**Solution**: 
- Ensure all required fields are filled (Material, Anodising Type)
- Try refreshing the page
- Check browser console for JavaScript errors

### Issue: PDF not generating
**Solution**:
- Install ReportLab: `pip install reportlab`
- Check GST number field - affects PDF content
- Ensure job has at least one item

### Issue: Customer not found
**Solution**:
- Add customer via Admin panel or API
- Use `load_sample_data` command to load test data

### Issue: Database errors
**Solution**:
```bash
# Reset database (CAUTION: Deletes all data)
python manage.py migrate billing zero
python manage.py migrate
python manage.py load_sample_data
```

### Issue: Static files not loading
**Solution**:
```bash
python manage.py collectstatic --noinput
```

---

## 📞 Support & Customization

### Common Customizations

**1. Change GST Rate**
- Edit settings.py or hardcode in invoice creation

**2. Add New Anodising Type**
- Admin panel: Add to AnodisingType model
- API: POST to `/api/anodising-types/`

**3. Modify PDF Template**
- Edit `views.py` → `InvoiceViewSet.export_pdf()` method

**4. Change Currency**
- Replace `₹` with your currency symbol throughout templates

---

## 📚 File Structure
```
anodising_billing/
├── manage.py
├── requirements.txt
├── db.sqlite3
│
├── anodising_config/           # Project settings
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
│
├── billing/                    # Main app
│   ├── models.py              # Database models
│   ├── views.py               # API & HTML views
│   ├── serializers.py         # DRF serializers
│   ├── urls.py                # URL routing
│   ├── admin.py               # Admin panel
│   │
│   ├── templates/             # HTML templates
│   │   ├── billing_form_new.html
│   │   ├── dashboard.html
│   │   ├── job_list.html
│   │   └── job_detail.html
│   │
│   ├── static/                # CSS/JS
│   │   ├── css/
│   │   └── js/
│   │
│   └── management/
│       └── commands/
│           └── load_sample_data.py
```

---

## ✅ Best Practices

1. **Always select GST number** - Affects invoice calculation
2. **Double-check dimensions** - Small errors compound
3. **Save drafts regularly** - Use browser back button carefully
4. **Download PDF immediately** - Invoice might not be accessible later
5. **Maintain updated rates** - Update master data regularly

---

**Created by**: Jai Matha Di Anodising Team  
**Version**: 1.0  
**Last Updated**: 2026
