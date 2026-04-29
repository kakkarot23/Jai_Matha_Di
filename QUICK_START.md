# 🚀 QUICK START GUIDE - Jai Matha Di Anodising Billing System

Get up and running in 5 minutes!

---

## ⚡ Step-by-Step Setup

### 1️⃣ Install Dependencies (1 min)
```bash
pip install -r requirements.txt
```

### 2️⃣ Setup Database (1 min)
```bash
python manage.py migrate
```

### 3️⃣ Load Sample Data (1 min)
```bash
python manage.py load_sample_data
```

### 4️⃣ Create Admin Account (1 min)
```bash
python manage.py createsuperuser
# Follow prompts to create username/password
```

### 5️⃣ Start Server (1 min)
```bash
python manage.py runserver
```

---

## 🎯 First Job Quote - Step by Step

### Access the App
Open your browser: **http://localhost:8000/**

### 1. Go to Billing Page
Click: **Create New Quote/Invoice** button
Or visit: http://localhost:8000/billing/

### 2. Select Customer
- Click dropdown: "Select Customer"
- Choose: **ABC Manufacturing Ltd** (pre-loaded)
- Details auto-fill automatically ✨

### 3. Add Job Details
- **Job Number**: Leave empty (auto-generated)
- **Date**: Should show today's date
- **Due Date**: Select 7 days from today

### 4. Add First Item
Click: **Add New Item**

**Fill these fields:**
```
Material/Part:    Aluminium Sheet
Length:           10 ft
Width:            5 ft
Quantity:         1
Anodising Type:   Hard Anodising (₹150)
Thickness:        25µ (x1.6)
Color/Finish:     Gold
Process Charges:  Cleaning, Polishing
```

**Area calculated**: 10 × 5 × 1 = **50 sq.ft** ✓

### 5. Review Costs
The system auto-calculates:
```
Base Cost:           50 × 150 = ₹7,500
Thickness Cost:      7,500 × (1.6 - 1) = ₹4,500
Color Cost:          50 × 100 = ₹5,000
Process Cost:        (25 + 50) × 2 = ₹150
────────────────────────────────
Item Total:                          ₹17,150
```

### 6. Add More Items (Optional)
Click: **Add New Item** again
- Repeat steps for different materials
- Each item is calculated independently

### 7. Apply Discounts (Optional)
**Additional Options** section:
- **Discount**: 5% → Reduces subtotal by 5%
- **Wastage**: 5% → Adds 5% for handling losses
- **Transport**: ₹500 → Fixed delivery charge

### 8. Generate Invoice
Click: **Save & Generate Invoice**

✨ **Result:**
- Quote is saved in system
- PDF invoice downloads automatically
- You can send this PDF to customer

---

## 💰 Understanding Calculations

### The Formula
```
Total Cost Per Item = 
    (Area × Anodising Rate) +
    (Base Cost × (Thickness Multiplier - 1)) +
    (Area × Color Rate) +
    (Process Charges) 
```

### Example:
```
Material:         Aluminium Sheet 5 sq.ft
Anodising Type:   Hard (₹150/sq.ft)
Thickness:        25µ (multiplier 1.6)
Color:            Gold (₹100/sq.ft)
Processes:        Cleaning ₹25/sq.ft + Polishing ₹50/sq.ft

Calculation:
Base Cost        = 50 × 150 = ₹7,500
Thickness Add    = 7,500 × (1.6 - 1) = ₹4,500
Color Cost       = 50 × 100 = ₹5,000
Process Cost     = (50 × 25) + (50 × 50) = ₹3,750
───────────────────────────────────────
ITEM TOTAL = ₹20,750

With 18% GST = ₹20,750 × 1.18 = ₹24,485
```

---

## 📊 Where to Find Things

| Feature | URL | Description |
|---------|-----|-------------|
| Dashboard | `/` | Overview & stats |
| Create Quote | `/billing/` | New quote/invoice |
| All Jobs | `/jobs/` | Job listing |
| Job Details | `/jobs/{id}/` | View single job |
| Admin Panel | `/admin/` | Manage data |
| API | `/api/` | API endpoints |

---

## 🔧 Common Tasks

### Add a New Customer
**Option 1: Via Admin Panel**
1. Go to: http://localhost:8000/admin/
2. Login with superuser credentials
3. Click: **Customers** → **Add Customer**
4. Fill details and save

**Option 2: Via API**
```bash
curl -X POST http://localhost:8000/api/customers/ \
  -H "Content-Type: application/json" \
  -d '{
    "name": "New Customer",
    "phone": "9876543210",
    "email": "email@company.com",
    "gst_number": "GST123456"
  }'
```

### Update Anodising Rates
1. Admin Panel → **Anodising Types**
2. Click on type to edit
3. Change **Base Rate** (₹/sq.ft)
4. Click **Save**

### Download Existing Invoice
1. Go to **Jobs** → Select job
2. Scroll to **Invoice Section**
3. Click: **Download PDF Invoice**

### View All Invoices
API: `GET /api/invoices/`

Filters available:
- By Customer: `?customer_id=1`
- By Status: `?status=paid`
- Pending: `/api/invoices/pending/`

---

## ⚙️ System Parameters (You Can Customize)

### In Admin Panel - Change These Anytime:

**1. Anodising Type Rates (₹/sq.ft)**
- Natural: ₹100 (changeable)
- Hard: ₹150 (changeable)
- Color: ₹120 (changeable)

**2. Thickness Multipliers**
- 10µ: 1.0x (changeable)
- 15µ: 1.2x (changeable)
- 25µ: 1.6x (changeable)

**3. Color/Finish Charges (₹/sq.ft)**
- Silver: ₹50 (changeable)
- Black: ₹75 (changeable)
- Gold: ₹100 (changeable)

**4. Process Charges**
- Cleaning: ₹25/sq.ft (changeable)
- Polishing: ₹50/sq.ft (changeable)
- Sealing: ₹20/sq.ft (changeable)

**5. Tax Rate**
- Default: 18% GST
- Change in invoice creation code (advanced)

---

## 🔑 Key Features at a Glance

✅ **Real-time Calculations** - See prices as you type  
✅ **Professional Invoices** - PDF download ready  
✅ **Customer Management** - Store all customer data  
✅ **Job Tracking** - Never lose a quote  
✅ **Easy Pricing** - Manage rates in admin panel  
✅ **Multi-item Jobs** - Add multiple parts/materials  
✅ **GST Compliance** - Automatic 18% GST  
✅ **Discount Support** - % based discounts  

---

## 📞 Quick Troubleshooting

### "Page not found" error
**Solution**: Make sure server is running
```bash
python manage.py runserver
```

### "No customers in dropdown"
**Solution**: Load sample data
```bash
python manage.py load_sample_data
```

### "PDF not downloading"
**Solution**: Install ReportLab
```bash
pip install reportlab
```

### "Database error"
**Solution**: Reset database
```bash
python manage.py migrate billing zero
python manage.py migrate
```

---

## 🎓 Next Steps

1. **Explore Admin Panel** - Customize all parameters
2. **Create Real Customers** - Add your actual clients
3. **Set Accurate Rates** - Enter your real pricing
4. **Test Full Workflow** - Create a quote, generate invoice
5. **Deploy to Production** - Use proper web server (Gunicorn/Nginx)

---

## 📱 Mobile Access

The app works on mobile devices too!  
- Responsive design with Bootstrap 5
- Touch-friendly buttons
- Mobile-optimized forms

---

## 🔐 Security Notes

⚠️ **Before going live:**
- Change `SECRET_KEY` in settings.py
- Set `DEBUG = False`
- Use environment variables for sensitive data
- Set up HTTPS
- Use a proper database (PostgreSQL recommended)
- Deploy to production server

---

**Happy Billing! 🎉**

For more help, see: **BILLING_SYSTEM_GUIDE.md**
