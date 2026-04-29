# Quick Start Guide for Aluminium Anodising Billing System

## 🚀 5-Minute Setup

### 1. Prerequisites Check
```bash
python --version  # Should be 3.8 or higher
pip --version     # Should be installed
```

### 2. Virtual Environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Database Setup
```bash
python manage.py makemigrations
python manage.py migrate
```

### 5. Create Admin User
```bash
python manage.py createsuperuser
```
Follow the prompts to set username, email, and password.

### 6. Load Sample Data (Optional but Recommended)
```bash
python manage.py load_sample_data
```

### 7. Start Server
```bash
python manage.py runserver
```

### 8. Access the Application

| URL | Purpose |
|-----|---------|
| http://localhost:8000 | Dashboard (if frontend is set up) |
| http://localhost:8000/admin | Admin Panel |
| http://localhost:8000/api | API Root |
| http://localhost:8000/api/customers | Customers API |
| http://localhost:8000/api/jobs | Jobs API |
| http://localhost:8000/api/invoices | Invoices API |

---

## 📊 Typical Workflow

### Step 1: Add Master Data via Admin
1. Go to http://localhost:8000/admin
2. Login with superuser credentials
3. Add:
   - Anodising Types with rates
   - Thickness levels with multipliers
   - Colors with additional costs
   - Process Charges
   - Sample Customers

### Step 2: Create a Job (via Admin or API)

**Via Admin:**
- Navigate to Jobs
- Create new job for a customer
- Save

**Via API:**
```bash
curl -X POST http://localhost:8000/api/jobs/ \
  -H "Content-Type: application/json" \
  -d '{"customer": 1, "job_number": "JOB001"}'
```

### Step 3: Add Items to Job

**Via Admin:**
- Open the job
- Add items in the inline section
- Fill dimensions, anodising type, thickness, color
- Save

**Via API:**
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
    "color": 1
  }'
```

### Step 4: View Calculations
```bash
curl http://localhost:8000/api/jobs/1/detailed/
```

### Step 5: Generate Invoice
```bash
curl -X POST http://localhost:8000/api/jobs/1/generate_invoice/
```

---

## 🔍 Testing the API

### Using cURL
```bash
# List all customers
curl http://localhost:8000/api/customers/

# List all jobs
curl http://localhost:8000/api/jobs/

# Get specific job
curl http://localhost:8000/api/jobs/1/

# Get job summary
curl http://localhost:8000/api/jobs/summary/
```

### Using Python
```python
import requests

# Get customers
response = requests.get('http://localhost:8000/api/customers/')
customers = response.json()
print(customers)

# Get jobs
response = requests.get('http://localhost:8000/api/jobs/')
jobs = response.json()
print(jobs)
```

### Using Postman
1. Download Postman
2. Create requests to http://localhost:8000/api/
3. Try different endpoints:
   - GET /api/customers/
   - POST /api/jobs/
   - GET /api/jobs/{id}/detailed/
   - POST /api/jobs/{id}/generate_invoice/

---

## 📝 Common Tasks

### Add a New Customer
```bash
curl -X POST http://localhost:8000/api/customers/ \
  -H "Content-Type: application/json" \
  -d '{
    "name": "New Company",
    "phone": "9876543210",
    "email": "contact@newcompany.com",
    "gst_number": "GST123456"
  }'
```

### Update Anodising Rates
1. Go to Admin → Anodising Types
2. Click on the type you want to update
3. Change the base_rate
4. Save

### Mark Job as Completed
```bash
curl -X POST http://localhost:8000/api/jobs/1/mark_completed/
```

### Mark Invoice as Paid
```bash
curl -X POST http://localhost:8000/api/invoices/1/mark_paid/
```

---

## 🐛 Troubleshooting

### Port 8000 already in use
```bash
python manage.py runserver 8001
```

### Database locked
```bash
rm db.sqlite3
python manage.py migrate
```

### Missing migrations
```bash
python manage.py makemigrations billing
python manage.py migrate
```

### Clear all data (Development only)
```bash
python manage.py flush
python manage.py migrate
python manage.py load_sample_data
```

---

## 🎯 Next Steps

1. **Customize Admin Interface** - Edit `billing/admin.py`
2. **Add Authentication** - Implement token-based auth in settings
3. **Build Frontend** - Create React/Vue dashboard
4. **PDF Generation** - Implement using reportlab
5. **Email Integration** - Send invoices via email
6. **Production Deployment** - Use Gunicorn + Nginx

---

## 📚 Important Files to Know

| File | Purpose |
|------|---------|
| `manage.py` | Django management utility |
| `anodising_config/settings.py` | Project settings |
| `billing/models.py` | Database models |
| `billing/views.py` | API endpoints |
| `billing/serializers.py` | Data serialization |
| `billing/admin.py` | Admin interface |
| `requirements.txt` | Python dependencies |

---

## 💡 Tips

- Always run migrations after model changes: `python manage.py migrate`
- Use Django shell for testing: `python manage.py shell`
- Check API documentation at each endpoint for available filters and actions
- Use `?format=json` at end of URLs for JSON response format
- API supports pagination: `?page=2&page_size=10`

---

**Happy Billing! 🎉**

For detailed documentation, see [README.md](README.md)
