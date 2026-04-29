# Aluminium Anodising Billing Web Application

A comprehensive Django REST API application for managing aluminium anodising operations, billing, and invoice generation. Built with Django, Django REST Framework, and SQLite/PostgreSQL.

## 🎯 Features

### Core Functionality
- **Customer Management**: Store and manage customer details with GST information
- **Material/Item Master**: Track different types of materials and alloys
- **Anodising Process Configuration**: Multiple anodising types with rates
- **Thickness & Color Management**: Flexible thickness levels and color options
- **Job Management**: Create and track anodising jobs with detailed item listings
- **Automatic Cost Calculation**: Real-time calculation based on:
  - Surface area (length × width × quantity)
  - Anodising type and base rates
  - Thickness multipliers
  - Color/finish costs
  - Additional process charges
- **Invoice Generation**: Auto-generated invoices with GST calculations
- **REST API**: Complete RESTful API for all operations

### Business Logic
```
Customer → Job → Items → Area Calculation → Cost Calculation → Invoice
```

## 📋 Database Schema

### Master Tables
- **Customers**: Client information with tax details
- **Items**: Material types (sheets, profiles, extrusions)
- **AnodisingType**: Natural, Hard, Colour anodising with base rates
- **Thickness**: Micron levels (10µ, 15µ, 25µ, etc.) with multipliers
- **Color**: Color/finish options with additional costs
- **ProcessCharge**: Additional charges (cleaning, etching, polishing, sealing)

### Transaction Tables
- **Jobs**: Work orders linked to customers
- **JobItems**: Individual items within a job with dimensions and processes
- **Invoices**: Generated invoices with tax calculations

## 🚀 Installation & Setup

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)
- Virtual environment (recommended)

### Step 1: Clone/Download Project
```bash
cd anodising_billing
```

### Step 2: Create Virtual Environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Database Setup
```bash
# Create migrations
python manage.py makemigrations

# Apply migrations
python manage.py migrate

# Create superuser for admin panel
python manage.py createsuperuser
# Follow prompts to set username, email, and password
```

### Step 5: Run Development Server
```bash
python manage.py runserver
```

Server will start at `http://localhost:8000`

## 📱 Access Points

### Admin Panel
- **URL**: `http://localhost:8000/admin`
- **Use Case**: Manage configurations, rates, and master data
- **Login**: Use superuser credentials created above

### API Documentation
- **Base URL**: `http://localhost:8000/api`
- **Documentation**: Available via interactive API browsing at endpoints

### Dashboard (Frontend - Optional)
- **URL**: `http://localhost:8000`
- **Note**: Basic HTML template included; customize as needed

## 🔌 REST API Endpoints

### Customers
```
GET    /api/customers/                 - List all customers
POST   /api/customers/                 - Create new customer
GET    /api/customers/{id}/            - Get customer details
PUT    /api/customers/{id}/            - Update customer
DELETE /api/customers/{id}/            - Delete customer
GET    /api/customers/active_only/     - Get active customers only
```

### Jobs
```
GET    /api/jobs/                      - List all jobs
POST   /api/jobs/                      - Create new job
GET    /api/jobs/{id}/                 - Get job details
PUT    /api/jobs/{id}/                 - Update job
DELETE /api/jobs/{id}/                 - Delete job
GET    /api/jobs/summary/              - Get jobs summary
GET    /api/jobs/pending/              - Get pending jobs
GET    /api/jobs/by_customer/          - Get jobs by customer (with customer_id param)
GET    /api/jobs/{id}/detailed/        - Get detailed job info
POST   /api/jobs/{id}/add_item/        - Add item to job
POST   /api/jobs/{id}/calculate/       - Recalculate job costs
POST   /api/jobs/{id}/mark_completed/  - Mark job as completed
POST   /api/jobs/{id}/generate_invoice/- Generate invoice for job
```

### Items
```
GET    /api/items/                     - List all items
POST   /api/items/                     - Create new item
GET    /api/items/{id}/                - Get item details
PUT    /api/items/{id}/                - Update item
DELETE /api/items/{id}/                - Delete item
```

### Configuration Masters
```
GET    /api/anodising-types/           - List anodising types
GET    /api/thickness/                 - List thickness levels
GET    /api/colors/                    - List colors
GET    /api/process-charges/           - List process charges
```

### Invoices
```
GET    /api/invoices/                  - List all invoices
POST   /api/invoices/                  - Create invoice
GET    /api/invoices/{id}/             - Get invoice details
PUT    /api/invoices/{id}/             - Update invoice
DELETE /api/invoices/{id}/             - Delete invoice
GET    /api/invoices/pending/          - Get pending invoices
GET    /api/invoices/by_customer/      - Get invoices by customer
POST   /api/invoices/{id}/mark_paid/   - Mark invoice as paid
GET    /api/invoices/{id}/export_pdf/  - Export invoice as PDF
```

## 📊 Cost Calculation Formula

For each job item:

```
1. Area = Length × Width × Quantity

2. Base Cost = Area × Anodising Base Rate

3. Thickness Cost = Base Cost × Thickness Multiplier

4. Color Cost = Area × Color Rate (if color selected)

5. Process Cost = Sum of:
   - For per-area charges: Area × Charge Rate
   - For fixed charges: Fixed Charge Amount

6. Item Total = Thickness Cost + Color Cost + Process Cost

7. Job Total = Sum of all Item Totals

8. GST = Job Total × GST% (default 18%)

9. Invoice Total = Job Total + GST - Discount
```

## 💡 Usage Examples

### Example 1: Create a Job
```bash
curl -X POST http://localhost:8000/api/jobs/ \
  -H "Content-Type: application/json" \
  -d '{
    "customer": 1,
    "job_number": "JOB-001",
    "status": "draft",
    "description": "Anodising for aluminium sheets"
  }'
```

### Example 2: Add Item to Job
```bash
curl -X POST http://localhost:8000/api/jobs/1/add_item/ \
  -H "Content-Type: application/json" \
  -d '{
    "item": 1,
    "shape": "sheet",
    "length": 100,
    "width": 50,
    "quantity": 5,
    "anodising_type": 1,
    "thickness": 1,
    "color": 1,
    "processes": [1, 2]
  }'
```

### Example 3: Get Job Details
```bash
curl http://localhost:8000/api/jobs/1/detailed/
```

### Example 4: Generate Invoice
```bash
curl -X POST http://localhost:8000/api/jobs/1/generate_invoice/
```

## 🛠️ Admin Configuration

1. **Login to Django Admin**: `http://localhost:8000/admin`
2. **Add Base Data**:
   - Create Anodising Types with rates
   - Add Thickness levels with multipliers
   - Create Color options with rates
   - Add Process Charges
   - Create/Import Customers

3. **Create Jobs**:
   - Use admin panel or API to create jobs
   - Add items with dimensions and processes
   - Costs are calculated automatically

4. **Generate Invoices**:
   - Mark job as completed
   - Use API or admin to generate invoice
   - View and print invoice

## 📈 Reports & Analytics

Access from Django admin or API:
- Total jobs and revenue
- Jobs by status
- Customer billing history
- Invoice status tracking
- Revenue trends

## 🔒 Security Considerations

For production deployment:
1. Change `SECRET_KEY` in `settings.py`
2. Set `DEBUG = False`
3. Configure `ALLOWED_HOSTS`
4. Use environment variables for sensitive data
5. Use PostgreSQL instead of SQLite
6. Enable HTTPS
7. Set up proper authentication and permissions
8. Use CORS configuration appropriately

## 📝 Configuration

Edit `anodising_config/settings.py`:

```python
# Database (change from SQLite to PostgreSQL for production)
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'anodising_db',
        'USER': 'your_db_user',
        'PASSWORD': 'your_db_password',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}

# GST and Tax Settings
# Modify in Invoice model or admin

# Rate Configuration
# Modify via Django admin panel
```

## 🐛 Troubleshooting

### Issue: `ModuleNotFoundError: No module named 'django'`
**Solution**: Ensure virtual environment is activated and requirements are installed
```bash
pip install -r requirements.txt
```

### Issue: `django.db.migrations.graph.CircularDependencyError`
**Solution**: Delete `db.sqlite3` and `migrations` folder, then:
```bash
python manage.py makemigrations
python manage.py migrate
```

### Issue: Port 8000 already in use
**Solution**: Specify different port
```bash
python manage.py runserver 8001
```

## 📦 Project Structure

```
anodising_billing/
├── manage.py                          # Django management script
├── requirements.txt                   # Python dependencies
├── anodising_config/                  # Project settings
│   ├── settings.py                    # Django settings
│   ├── urls.py                        # Main URL configuration
│   ├── wsgi.py                        # WSGI configuration
│   └── asgi.py                        # ASGI configuration
├── billing/                           # Main app
│   ├── models.py                      # Database models
│   ├── views.py                       # API views
│   ├── serializers.py                 # DRF serializers
│   ├── urls.py                        # App URLs
│   ├── admin.py                       # Django admin configuration
│   ├── apps.py                        # App configuration
│   ├── tests.py                       # Unit tests
│   ├── migrations/                    # Database migrations
│   ├── templates/                     # HTML templates
│   └── static/                        # CSS, JS, images
└── db.sqlite3                         # SQLite database (development)
```

## 🚀 Deployment

### Using Gunicorn (Production)
```bash
pip install gunicorn
gunicorn anodising_config.wsgi:application --bind 0.0.0.0:8000
```

### Using Docker (Optional)
Create a `Dockerfile`:
```dockerfile
FROM python:3.11
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["gunicorn", "anodising_config.wsgi:application", "--bind", "0.0.0.0:8000"]
```

## 📚 API Response Examples

### Job Response
```json
{
  "id": 1,
  "customer": 1,
  "customer_name": "ABC Manufacturing",
  "job_number": "JOB-001",
  "status": "confirmed",
  "status_display": "Confirmed",
  "date": "2024-04-28",
  "due_date": "2024-05-10",
  "items": [
    {
      "id": 1,
      "item_name": "Aluminium Sheet",
      "shape": "sheet",
      "length": 100,
      "width": 50,
      "quantity": 5,
      "area": 25000,
      "total_cost": 75000,
      "anodising_type_name": "Natural Anodising",
      "thickness_value": "10µ",
      "color_name": "Silver"
    }
  ],
  "total_area": 25000,
  "total_cost": 75000
}
```

### Invoice Response
```json
{
  "id": 1,
  "invoice_number": "INV-20240428120530",
  "job_number": "JOB-001",
  "customer_name": "ABC Manufacturing",
  "status": "issued",
  "subtotal": 75000,
  "gst_percent": 18,
  "gst_amount": 13500,
  "discount_amount": 0,
  "total": 88500,
  "issue_date": "2024-04-28",
  "due_date": "2024-05-28"
}
```

## 🤝 Contributing

To contribute to this project:
1. Create a feature branch
2. Make your changes
3. Submit a pull request

## 📄 License

This project is open source and available under the MIT License.

## 📞 Support

For issues, questions, or suggestions:
- Check existing documentation
- Review API endpoints
- Test with Django admin panel first
- Enable Django DEBUG mode for detailed error messages

## 🎓 Learning Resources

- [Django Documentation](https://docs.djangoproject.com/)
- [Django REST Framework](https://www.django-rest-framework.org/)
- [Python Documentation](https://docs.python.org/3/)

---

**Last Updated**: April 28, 2024  
**Version**: 1.0.0  
**Status**: Production Ready
