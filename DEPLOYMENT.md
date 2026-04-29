# Deployment Guide - Aluminium Anodising Billing System

## 📋 Table of Contents

1. [Development Environment](#development-environment)
2. [Production Deployment](#production-deployment)
3. [Docker Deployment](#docker-deployment)
4. [Heroku Deployment](#heroku-deployment)
5. [AWS/Cloud Deployment](#awscloud-deployment)
6. [Security Checklist](#security-checklist)
7. [Monitoring and Maintenance](#monitoring-and-maintenance)

---

## Development Environment

### Setup
```bash
# Clone repository
git clone <repo-url>
cd anodising_billing

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Setup database
python manage.py makemigrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Load sample data
python manage.py load_sample_data

# Run development server
python manage.py runserver
```

---

## Production Deployment

### 1. Server Preparation

#### Requirements
- Python 3.8+
- PostgreSQL 10+
- Nginx (or Apache)
- Gunicorn
- Linux server (Ubuntu 20.04 LTS recommended)

### 2. Environment Setup

```bash
# SSH into server
ssh user@server.com

# Update system
sudo apt update && sudo apt upgrade -y

# Install dependencies
sudo apt install -y python3-pip python3-venv postgresql postgresql-contrib nginx

# Create app user
sudo useradd -m -s /bin/bash anodising

# Switch to app user
sudo su - anodising
```

### 3. Application Deployment

```bash
# Clone repository
git clone <repo-url> ~/anodising_billing
cd ~/anodising_billing

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
pip install gunicorn psycopg2-binary
```

### 4. PostgreSQL Setup

```bash
# As postgres user
sudo -u postgres psql

# Create database and user
CREATE DATABASE anodising_db;
CREATE USER anodising_user WITH PASSWORD 'strong_password_here';
ALTER ROLE anodising_user SET client_encoding TO 'utf8';
ALTER ROLE anodising_user SET default_transaction_isolation TO 'read committed';
ALTER ROLE anodising_user SET default_transaction_deferrable TO on;
ALTER ROLE anodising_user SET timezone TO 'UTC';
GRANT ALL PRIVILEGES ON DATABASE anodising_db TO anodising_user;
\q
```

### 5. Django Configuration

Create `.env` file:
```
DEBUG=False
SECRET_KEY=your-random-secret-key-here
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com
DATABASE_ENGINE=django.db.backends.postgresql
DATABASE_NAME=anodising_db
DATABASE_USER=anodising_user
DATABASE_PASSWORD=strong_password_here
DATABASE_HOST=localhost
DATABASE_PORT=5432
```

Update `settings.py`:
```python
from pathlib import Path
import os
from dotenv import load_dotenv

load_dotenv()

DEBUG = os.getenv('DEBUG', 'False') == 'True'
SECRET_KEY = os.getenv('SECRET_KEY')
ALLOWED_HOSTS = os.getenv('ALLOWED_HOSTS', '').split(',')

DATABASES = {
    'default': {
        'ENGINE': os.getenv('DATABASE_ENGINE'),
        'NAME': os.getenv('DATABASE_NAME'),
        'USER': os.getenv('DATABASE_USER'),
        'PASSWORD': os.getenv('DATABASE_PASSWORD'),
        'HOST': os.getenv('DATABASE_HOST'),
        'PORT': os.getenv('DATABASE_PORT'),
    }
}

STATIC_ROOT = '/home/anodising/anodising_billing/staticfiles'
MEDIA_ROOT = '/home/anodising/anodising_billing/media'
```

### 6. Database Migration

```bash
# From app directory
python manage.py makemigrations
python manage.py migrate
python manage.py collectstatic --noinput

# Create superuser
python manage.py createsuperuser
```

### 7. Gunicorn Setup

Create `/home/anodising/anodising_billing/gunicorn_config.py`:
```python
import multiprocessing

bind = "127.0.0.1:8000"
workers = multiprocessing.cpu_count() * 2 + 1
worker_class = "sync"
worker_connections = 1000
timeout = 30
keepalive = 2
max_requests = 1000
max_requests_jitter = 50
```

Create systemd service `/etc/systemd/system/anodising.service`:
```ini
[Unit]
Description=Anodising Billing System Gunicorn Service
After=network.target postgresql.service
Requires=postgresql.service

[Service]
Type=notify
User=anodising
Group=www-data
WorkingDirectory=/home/anodising/anodising_billing
Environment="PATH=/home/anodising/anodising_billing/venv/bin"
ExecStart=/home/anodising/anodising_billing/venv/bin/gunicorn \
          --config gunicorn_config.py \
          --access-logfile - \
          --error-logfile - \
          anodising_config.wsgi:application

[Install]
WantedBy=multi-user.target
```

Enable and start service:
```bash
sudo systemctl daemon-reload
sudo systemctl enable anodising
sudo systemctl start anodising
sudo systemctl status anodising
```

### 8. Nginx Configuration

Create `/etc/nginx/sites-available/anodising`:
```nginx
upstream anodising {
    server 127.0.0.1:8000;
}

server {
    listen 80;
    server_name yourdomain.com www.yourdomain.com;

    # Redirect to HTTPS
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name yourdomain.com www.yourdomain.com;

    # SSL Certificate (use Let's Encrypt)
    ssl_certificate /etc/letsencrypt/live/yourdomain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/yourdomain.com/privkey.pem;

    # Security headers
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-XSS-Protection "1; mode=block" always;

    # Client size limit
    client_max_body_size 10M;

    # Static files
    location /static/ {
        alias /home/anodising/anodising_billing/staticfiles/;
        expires 30d;
        add_header Cache-Control "public, immutable";
    }

    # Media files
    location /media/ {
        alias /home/anodising/anodising_billing/media/;
        expires 7d;
    }

    # Proxy to Gunicorn
    location / {
        proxy_pass http://anodising;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_redirect off;
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;
    }
}
```

Enable and restart nginx:
```bash
sudo ln -s /etc/nginx/sites-available/anodising /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

### 9. SSL Certificate (Let's Encrypt)

```bash
sudo apt install certbot python3-certbot-nginx
sudo certbot certonly --nginx -d yourdomain.com -d www.yourdomain.com
```

---

## Docker Deployment

### Dockerfile
```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt
RUN pip install gunicorn

# Copy project
COPY . .

# Collect static files
RUN mkdir -p /app/staticfiles && \
    python manage.py collectstatic --noinput

# Create non-root user
RUN useradd -m appuser && chown -R appuser:appuser /app
USER appuser

# Expose port
EXPOSE 8000

# Run Gunicorn
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "3", "anodising_config.wsgi:application"]
```

### docker-compose.yml
```yaml
version: '3.8'

services:
  db:
    image: postgres:14
    environment:
      POSTGRES_DB: anodising_db
      POSTGRES_USER: anodising_user
      POSTGRES_PASSWORD: strong_password
    volumes:
      - postgres_data:/var/lib/postgresql/data
    ports:
      - "5432:5432"

  web:
    build: .
    command: >
      bash -c "python manage.py migrate &&
               python manage.py collectstatic --noinput &&
               gunicorn --bind 0.0.0.0:8000 anodising_config.wsgi:application"
    environment:
      DEBUG: "False"
      DATABASE_ENGINE: django.db.backends.postgresql
      DATABASE_NAME: anodising_db
      DATABASE_USER: anodising_user
      DATABASE_PASSWORD: strong_password
      DATABASE_HOST: db
      DATABASE_PORT: "5432"
    ports:
      - "8000:8000"
    depends_on:
      - db
    volumes:
      - ./static:/app/staticfiles
      - ./media:/app/media

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf:ro
      - ./static:/app/staticfiles:ro
      - ./media:/app/media:ro
    depends_on:
      - web

volumes:
  postgres_data:
```

### Deployment
```bash
docker-compose build
docker-compose up -d
docker-compose logs -f
```

---

## Heroku Deployment

### Setup
```bash
# Install Heroku CLI
curl https://cli.heroku.com/install.sh | sh

# Login
heroku login

# Create app
heroku create anodising-billing-app

# Add PostgreSQL
heroku addons:create heroku-postgresql:hobby-dev
```

### Procfile
```
web: gunicorn anodising_config.wsgi --log-file -
release: python manage.py migrate
```

### runtime.txt
```
python-3.11.0
```

### Deployment
```bash
git push heroku main
heroku open
```

---

## AWS/Cloud Deployment

### Using AWS Elastic Beanstalk

```bash
# Install EB CLI
pip install awsebcli

# Initialize
eb init -p python-3.11 anodising-app

# Create environment
eb create anodising-env

# Deploy
eb deploy

# Monitor
eb logs
eb status
```

### .ebextensions/django.config
```yaml
option_settings:
  aws:elasticbeanstalk:container:python:
    WSGIPath: anodising_config/wsgi.py
  aws:elasticbeanstalk:application:environment:
    PYTHONPATH: /var/app/current:$PYTHONPATH
    DEBUG: 'False'
commands:
  01_migrate:
    command: "source /var/app/venv/*/bin/activate && python manage.py migrate"
    leader_only: true
```

---

## Security Checklist

- [ ] Change `SECRET_KEY` in production
- [ ] Set `DEBUG = False`
- [ ] Use strong database password
- [ ] Enable SSL/HTTPS
- [ ] Configure `ALLOWED_HOSTS`
- [ ] Set up CORS properly
- [ ] Use environment variables for sensitive data
- [ ] Enable CSRF protection
- [ ] Use strong admin passwords
- [ ] Set up regular backups
- [ ] Enable logging and monitoring
- [ ] Run security checks: `python manage.py check --deploy`
- [ ] Keep dependencies updated
- [ ] Implement rate limiting
- [ ] Set up firewall rules

---

## Monitoring and Maintenance

### Health Checks
```bash
# Create health check endpoint in urls.py
path('health/', lambda request: JsonResponse({'status': 'ok'}))
```

### Logging Configuration
```python
# Add to settings.py
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {
        'file': {
            'level': 'INFO',
            'class': 'logging.FileHandler',
            'filename': '/var/log/anodising/django.log',
        },
    },
    'loggers': {
        'django': {
            'handlers': ['file'],
            'level': 'INFO',
        },
    },
}
```

### Backups
```bash
# PostgreSQL backup
pg_dump anodising_db > backup.sql

# Media files backup
tar -czf media_backup.tar.gz media/

# Scheduled backup (crontab)
0 2 * * * /home/anodising/backup.sh
```

### Monitoring Tools
- **Sentry** - Error tracking
- **New Relic** - Performance monitoring
- **Prometheus** - Metrics
- **ELK Stack** - Logging

---

## Troubleshooting

### Common Issues

**502 Bad Gateway**
```bash
sudo systemctl restart anodising
sudo tail -f /var/log/nginx/error.log
```

**Database Connection Error**
```bash
# Check PostgreSQL is running
sudo systemctl status postgresql

# Verify credentials
psql -U anodising_user -d anodising_db
```

**Static files not loading**
```bash
python manage.py collectstatic --clear --noinput
sudo systemctl restart anodising
```

**Out of memory**
```bash
# Check
free -h

# Increase swap
sudo fallocate -l 4G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile
```

---

## Support & Resources

- Django Documentation: https://docs.djangoproject.com/
- Gunicorn: https://gunicorn.org/
- Nginx: https://nginx.org/
- PostgreSQL: https://www.postgresql.org/docs/
- Docker: https://docs.docker.com/
- Heroku: https://devcenter.heroku.com/

---

**Last Updated**: April 28, 2024
