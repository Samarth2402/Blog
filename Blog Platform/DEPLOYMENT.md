# BlogHub Deployment Guide

Complete guide for deploying BlogHub to production.

## 📋 Pre-Deployment Checklist

- [ ] Environment variables configured
- [ ] Database set up (PostgreSQL recommended)
- [ ] Static files collected
- [ ] Media storage configured
- [ ] SSL certificate obtained
- [ ] Domain configured
- [ ] Email service configured
- [ ] Backup system in place
- [ ] Monitoring tools set up

## 🚀 Deployment Options

### Option 1: Heroku (Easiest)

#### Prerequisites
- Heroku account
- Heroku CLI installed

#### Steps

1. **Create Heroku app**
```bash
heroku login
heroku create your-blog-name
```

2. **Add PostgreSQL**
```bash
heroku addons:create heroku-postgresql:hobby-dev
```

3. **Set environment variables**
```bash
heroku config:set SECRET_KEY='your-secret-key'
heroku config:set DEBUG=False
heroku config:set ANTHROPIC_API_KEY='your-api-key'
```

4. **Create `Procfile`**
```
web: gunicorn blogsite.wsgi --log-file -
```

5. **Create `runtime.txt`**
```
python-3.11.0
```

6. **Update requirements.txt**
```bash
pip freeze > requirements.txt
echo "gunicorn==20.1.0" >> requirements.txt
echo "psycopg2-binary==2.9.6" >> requirements.txt
echo "whitenoise==6.4.0" >> requirements.txt
```

7. **Configure static files**
Add to `settings.py`:
```python
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',  # Add this
    # ... other middleware
]

STATICFILES_STORAGE = 'whitenoise.storage.CompressedManifestStaticFilesStorage'
```

8. **Deploy**
```bash
git init
git add .
git commit -m "Initial commit"
heroku git:remote -a your-blog-name
git push heroku main
```

9. **Run migrations**
```bash
heroku run python manage.py migrate
heroku run python manage.py createsuperuser
```

---

### Option 2: DigitalOcean App Platform

#### Steps

1. **Push code to GitHub**

2. **Create new app on DigitalOcean**
   - Connect GitHub repository
   - Select Python as runtime
   - Configure environment variables

3. **Add PostgreSQL database**
   - Add as a component
   - Get connection string

4. **Configure build settings**
Build Command: `pip install -r requirements.txt && python manage.py collectstatic --noinput`
Run Command: `gunicorn blogsite.wsgi`

5. **Deploy**
   - Click "Deploy"
   - Wait for deployment

---

### Option 3: AWS Elastic Beanstalk

#### Prerequisites
- AWS account
- EB CLI installed

#### Steps

1. **Initialize EB**
```bash
eb init -p python-3.11 blog-app
```

2. **Create environment**
```bash
eb create blog-env
```

3. **Configure database**
   - Add RDS PostgreSQL
   - Get connection details

4. **Set environment variables**
```bash
eb setenv SECRET_KEY='your-secret-key'
eb setenv DEBUG=False
eb setenv ANTHROPIC_API_KEY='your-api-key'
```

5. **Deploy**
```bash
eb deploy
```

---

### Option 4: VPS (DigitalOcean Droplet / Linode)

#### Prerequisites
- VPS server
- SSH access
- Domain name

#### Steps

1. **Connect to server**
```bash
ssh root@your-server-ip
```

2. **Update system**
```bash
apt update && apt upgrade -y
```

3. **Install dependencies**
```bash
apt install python3-pip python3-venv nginx postgresql postgresql-contrib -y
```

4. **Create user**
```bash
adduser bloguser
usermod -aG sudo bloguser
su - bloguser
```

5. **Clone repository**
```bash
git clone https://github.com/yourusername/blog-platform.git
cd blog-platform
```

6. **Set up virtual environment**
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pip install gunicorn
```

7. **Configure PostgreSQL**
```bash
sudo -u postgres psql
CREATE DATABASE blogdb;
CREATE USER bloguser WITH PASSWORD 'your-password';
GRANT ALL PRIVILEGES ON DATABASE blogdb TO bloguser;
\q
```

8. **Configure Django settings**
Create `.env` file:
```env
SECRET_KEY=your-secret-key
DEBUG=False
DATABASE_URL=postgres://bloguser:your-password@localhost/blogdb
ANTHROPIC_API_KEY=your-api-key
ALLOWED_HOSTS=your-domain.com,www.your-domain.com
```

9. **Run migrations**
```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py collectstatic
```

10. **Configure Gunicorn**
Create `/etc/systemd/system/blog.service`:
```ini
[Unit]
Description=Blog Gunicorn daemon
After=network.target

[Service]
User=bloguser
Group=www-data
WorkingDirectory=/home/bloguser/blog-platform
ExecStart=/home/bloguser/blog-platform/venv/bin/gunicorn \
          --workers 3 \
          --bind unix:/home/bloguser/blog-platform/blog.sock \
          blogsite.wsgi:application

[Install]
WantedBy=multi-user.target
```

11. **Start Gunicorn**
```bash
sudo systemctl start blog
sudo systemctl enable blog
```

12. **Configure Nginx**
Create `/etc/nginx/sites-available/blog`:
```nginx
server {
    listen 80;
    server_name your-domain.com www.your-domain.com;

    location = /favicon.ico { access_log off; log_not_found off; }
    
    location /static/ {
        root /home/bloguser/blog-platform;
    }
    
    location /media/ {
        root /home/bloguser/blog-platform;
    }

    location / {
        include proxy_params;
        proxy_pass http://unix:/home/bloguser/blog-platform/blog.sock;
    }
}
```

13. **Enable site**
```bash
sudo ln -s /etc/nginx/sites-available/blog /etc/nginx/sites-enabled
sudo nginx -t
sudo systemctl restart nginx
```

14. **Configure SSL with Let's Encrypt**
```bash
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d your-domain.com -d www.your-domain.com
```

---

## 🔧 Production Settings

### settings.py updates

```python
import os
from pathlib import Path
import dj_database_url

# Security settings
SECRET_KEY = os.environ.get('SECRET_KEY')
DEBUG = os.environ.get('DEBUG', 'False') == 'True'
ALLOWED_HOSTS = os.environ.get('ALLOWED_HOSTS', '').split(',')

# Database
DATABASES = {
    'default': dj_database_url.config(
        default=os.environ.get('DATABASE_URL'),
        conn_max_age=600
    )
}

# Static files
STATIC_ROOT = BASE_DIR / 'staticfiles'
STATICFILES_STORAGE = 'whitenoise.storage.CompressedManifestStaticFilesStorage'

# Media files (use S3 in production)
if not DEBUG:
    DEFAULT_FILE_STORAGE = 'storages.backends.s3boto3.S3Boto3Storage'
    AWS_ACCESS_KEY_ID = os.environ.get('AWS_ACCESS_KEY_ID')
    AWS_SECRET_ACCESS_KEY = os.environ.get('AWS_SECRET_ACCESS_KEY')
    AWS_STORAGE_BUCKET_NAME = os.environ.get('AWS_STORAGE_BUCKET_NAME')
    AWS_S3_REGION_NAME = os.environ.get('AWS_S3_REGION_NAME', 'us-east-1')

# Security headers
SECURE_SSL_REDIRECT = not DEBUG
SESSION_COOKIE_SECURE = not DEBUG
CSRF_COOKIE_SECURE = not DEBUG
SECURE_HSTS_SECONDS = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True
```

---

## 📊 Monitoring

### Set up Sentry for error tracking

```bash
pip install sentry-sdk
```

Add to `settings.py`:
```python
import sentry_sdk
from sentry_sdk.integrations.django import DjangoIntegration

sentry_sdk.init(
    dsn=os.environ.get('SENTRY_DSN'),
    integrations=[DjangoIntegration()],
    traces_sample_rate=1.0,
    send_default_pii=True
)
```

---

## 🔄 Continuous Deployment

### GitHub Actions

Create `.github/workflows/deploy.yml`:
```yaml
name: Deploy to Production

on:
  push:
    branches: [ main ]

jobs:
  deploy:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v2
    
    - name: Deploy to Heroku
      uses: akhileshns/heroku-deploy@v3.12.12
      with:
        heroku_api_key: ${{secrets.HEROKU_API_KEY}}
        heroku_app_name: "your-app-name"
        heroku_email: "your-email@example.com"
```

---

## 💾 Backup Strategy

### Database Backups

**Heroku**:
```bash
heroku pg:backups:schedule --at '02:00 America/Los_Angeles'
```

**Manual backup**:
```bash
pg_dump blogdb > backup_$(date +%Y%m%d).sql
```

### Media Files Backup

If using S3, configure versioning in AWS console.

For local storage, use cron jobs:
```bash
0 2 * * * tar -czf /backups/media_$(date +\%Y\%m\%d).tar.gz /path/to/media
```

---

## 🔍 Performance Optimization

### 1. Enable caching

```bash
pip install django-redis
```

```python
CACHES = {
    "default": {
        "BACKEND": "django_redis.cache.RedisCache",
        "LOCATION": os.environ.get('REDIS_URL'),
        "OPTIONS": {
            "CLIENT_CLASS": "django_redis.client.DefaultClient",
        }
    }
}
```

### 2. Use CDN for static files

- CloudFlare
- AWS CloudFront
- Fastly

### 3. Database optimization

```bash
python manage.py dbshell
CREATE INDEX idx_post_slug ON blog_post(slug);
CREATE INDEX idx_post_status ON blog_post(status);
CREATE INDEX idx_post_created ON blog_post(created_at);
```

---

## 📧 Email Configuration

### Using SendGrid

```python
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.sendgrid.net'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = 'apikey'
EMAIL_HOST_PASSWORD = os.environ.get('SENDGRID_API_KEY')
DEFAULT_FROM_EMAIL = 'noreply@yourdomain.com'
```

---

## 🚨 Troubleshooting

### Static files not loading
```bash
python manage.py collectstatic --noinput
```

### Database connection issues
Check DATABASE_URL environment variable

### 500 errors
Check logs:
```bash
heroku logs --tail  # Heroku
sudo journalctl -u blog  # VPS
```

### Out of memory
Increase dynos (Heroku) or upgrade VPS

---

## 📝 Post-Deployment Checklist

- [ ] Test all features
- [ ] Verify SSL certificate
- [ ] Check email sending
- [ ] Test AI chatbot
- [ ] Verify backups
- [ ] Set up monitoring alerts
- [ ] Test mobile responsiveness
- [ ] Run security scan
- [ ] Update DNS records
- [ ] Monitor error rates
- [ ] Check performance metrics

---

## 🎯 Maintenance

### Regular tasks

**Daily**:
- Monitor error rates
- Check server resources

**Weekly**:
- Review security logs
- Check backup integrity
- Update dependencies

**Monthly**:
- Security audit
- Performance review
- Database optimization
- Cost review

---

## 📞 Support Resources

- Django Documentation: https://docs.djangoproject.com/
- Deployment Checklist: https://docs.djangoproject.com/en/5.0/howto/deployment/checklist/
- Sentry: https://sentry.io/
- Heroku Docs: https://devcenter.heroku.com/

---

**Good luck with your deployment! 🚀**
