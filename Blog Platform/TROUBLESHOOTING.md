# BlogHub - Troubleshooting Guide

Common issues and their solutions.

---

## 🔴 Profile-Related Errors

### Error: "User has no profile" or "UNIQUE constraint failed: blog_profile.user_id"

**Cause**: Users created before profile system was set up, or signal issues.

**Solution 1: Fix Existing Database (Recommended)**
```bash
python manage.py shell < fix_profiles.py
```

**Solution 2: Fresh Start**
```bash
python reset_database.py
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
```

**Solution 3: Manual Fix**
```bash
python manage.py shell
```
```python
from django.contrib.auth.models import User
from blog.models import Profile

# Create profiles for all users without one
for user in User.objects.all():
    Profile.objects.get_or_create(user=user)
exit()
```

---

## 🔴 Migration Errors

### Error: "no such table: blog_profile"

**Solution**:
```bash
python manage.py makemigrations blog
python manage.py migrate
```

### Error: Migration conflicts

**Solution**:
```bash
# Delete all migration files (except __init__.py)
# Windows:
del blog\migrations\*.py
# Keep __init__.py, recreate it if deleted

# Mac/Linux:
find blog/migrations -name "*.py" ! -name "__init__.py" -delete

# Then recreate migrations
python manage.py makemigrations blog
python manage.py migrate
```

---

## 🔴 Static Files Not Loading

**Solution**:
```bash
python manage.py collectstatic --noinput
```

---

## 🔴 Import Errors

### Error: "ModuleNotFoundError: No module named 'blog'"

**Check**:
1. Is `blog` in `INSTALLED_APPS` in `settings.py`?
2. Does `blog/__init__.py` exist?
3. Does `blog/apps.py` have `BlogConfig` class?

**Solution**:
```python
# In blogsite/settings.py
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'blog',  # Make sure this is here
]
```

---

## 🔴 Admin Panel Issues

### Can't log in to admin

**Solution**:
```bash
python manage.py createsuperuser
```

### Models not showing in admin

**Check**: Are models registered in `blog/admin.py`?

---

## 🔴 Template Not Found Errors

### Error: "TemplateDoesNotExist at /"

**Solution**:
1. Check that `templates/` folder exists
2. Check `TEMPLATES` in `settings.py`:
```python
TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],  # This line is important
        'APP_DIRS': True,
        ...
    }
]
```

---

## 🔴 Media Files Not Showing

### Images not displaying

**Solution**:
1. Check `MEDIA_URL` and `MEDIA_ROOT` in settings.py
2. Add to `urls.py`:
```python
from django.conf import settings
from django.conf.urls.static import static

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
```

---

## 🔴 AI Chatbot Not Working

### Error: "I apologize, but I'm currently unable to process your request"

**Cause**: Anthropic API key not configured or incorrect.

**Solution**:
1. Get API key from https://console.anthropic.com/
2. Edit `blogsite/settings.py`:
```python
ANTHROPIC_API_KEY = 'your-actual-api-key-here'
```

---

## 🔴 Port Already in Use

### Error: "Error: That port is already in use."

**Solution**:
```bash
# Windows
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# Mac/Linux
lsof -ti:8000 | xargs kill -9

# Or use different port
python manage.py runserver 8001
```

---

## 🔴 Password Validation Errors

### Can't create user - password too common/similar

**Solution**:
Use a stronger password like: `Admin@12345`

Or temporarily disable validation in `settings.py`:
```python
AUTH_PASSWORD_VALIDATORS = []  # Empty list = no validation
```

---

## 🔴 CSRF Token Errors

### Error: "CSRF verification failed"

**Solution**:
1. Clear browser cookies
2. Hard refresh (Ctrl+F5 or Cmd+Shift+R)
3. Check that `{% csrf_token %}` is in all forms

---

## 🔴 Database Locked Error

### Error: "database is locked"

**Solution**:
```bash
# Close all terminal windows running Django
# Delete db.sqlite3-journal if it exists
# Restart server
python manage.py runserver
```

---

## 🔴 Slug Already Exists

### Error when creating post: "Post with this Slug already exists"

**Solution**: The slug is auto-generated from title. Use a different title or edit the slug field.

---

## 🔧 General Debugging Steps

1. **Check the error message carefully** - It usually tells you exactly what's wrong
2. **Check the traceback** - Look at the file and line number
3. **Verify settings.py** - Make sure all paths are correct
4. **Check migrations** - Run `python manage.py showmigrations`
5. **Clear cache**:
   ```bash
   python manage.py clearsessions
   ```
6. **Restart server** - Stop and start `runserver`

---

## 🆘 Still Having Issues?

### Debug Mode

Make sure `DEBUG = True` in `settings.py` during development to see detailed errors.

### Check Django Version

```bash
python -m django --version
# Should be 4.2.7 or later
```

### Check Python Version

```bash
python --version
# Should be 3.8 or later
```

### Verify Installation

```bash
pip install -r requirements.txt
```

---

## 🔄 Nuclear Option: Complete Reset

If nothing works, start completely fresh:

```bash
# 1. Delete database
del db.sqlite3  # Windows
rm db.sqlite3   # Mac/Linux

# 2. Delete migrations
del blog\migrations\*.py  # Windows (keep __init__.py)
rm blog/migrations/*.py   # Mac/Linux (keep __init__.py)

# 3. Recreate migrations
python manage.py makemigrations blog
python manage.py migrate

# 4. Create superuser
python manage.py createsuperuser

# 5. Load sample data (optional)
python manage.py shell < load_sample_data.py

# 6. Run server
python manage.py runserver
```

---

## 📝 Need More Help?

1. Check the error in browser (if DEBUG=True)
2. Check terminal output
3. Check `db.sqlite3` exists
4. Verify all files are present
5. Make sure you're in the right directory

---

**Last Updated**: February 2026
