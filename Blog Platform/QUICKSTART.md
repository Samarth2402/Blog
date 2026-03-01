# BlogHub - Quick Start Guide

## 🚀 Get Started in 5 Minutes!

### Step 1: Install Django (if not installed)
```bash
pip install django==5.0.1
```

### Step 2: Set Up Database
```bash
cd blog_platform
python manage.py makemigrations blog
python manage.py migrate
```

### Step 3: Create Admin User
```bash
python manage.py createsuperuser
# Enter username, email, and password when prompted
# Use a strong password like: Admin@12345
```

### Step 4: Run the Server
```bash
python manage.py runserver
```

### Step 5: Access Your Blog
- **Main Site**: http://localhost:8000
- **Admin Panel**: http://localhost:8000/admin

---

## ⚠️ If You Get Profile Errors

If you see errors like "User has no profile" or "UNIQUE constraint failed":

**Quick Fix**:
```bash
python manage.py shell < fix_profiles.py
```

**Or Reset Database**:
```bash
python reset_database.py
python manage.py makemigrations blog
python manage.py migrate
python manage.py createsuperuser
```

See **TROUBLESHOOTING.md** for more solutions.

---

## 📝 First Steps After Login

### As an Admin:
1. Go to http://localhost:8000/admin
2. Create some **Categories** (e.g., Technology, Travel, Lifestyle)
3. Create some **Tags** (e.g., Python, Django, AI, Web Development)

### As a User:
1. Register an account at http://localhost:8000/register
2. Click "New Post" in the navigation bar
3. Write your first blog post!
4. Add a category and tags
5. Click "Save Post"

---

## 🤖 Enable AI Chatbot

The AI chatbot requires an Anthropic API key:

1. Get your API key from https://console.anthropic.com/
2. Open `blogsite/settings.py`
3. Find this line:
   ```python
   ANTHROPIC_API_KEY = 'your-anthropic-api-key-here'
   ```
4. Replace with your actual API key
5. Restart the server

Now when you view any blog post, you'll see an AI chatbot button in the bottom-right corner!

---

## 🎨 Customization Tips

### Change Site Name
Edit `templates/base.html` and replace "BlogHub" with your site name.

### Change Colors
In `templates/base.html`, find the CSS variables:
```css
:root {
    --primary-color: #6366f1;
    --secondary-color: #8b5cf6;
}
```

### Add Your Logo
Replace the `<i class="fas fa-blog"></i>` icon in the navbar with your logo image.

---

## 🐛 Troubleshooting

### "Module not found" error
```bash
pip install -r requirements.txt
```

### Database errors
```bash
python reset_database.py
python manage.py makemigrations blog
python manage.py migrate
```

### Static files not loading
```bash
python manage.py collectstatic --noinput
```

### Profile errors
```bash
python manage.py shell < fix_profiles.py
```

**For more solutions**, see **TROUBLESHOOTING.md**

---

## 📚 Next Steps

1. Read the full README.md for advanced features
2. Explore the admin panel
3. Create multiple posts with different categories
4. Test the AI chatbot on your posts
5. Customize the design to match your brand

---

## 🎯 Key Features to Try

- ✅ Write and publish posts
- ✅ Add comments
- ✅ Like and bookmark posts
- ✅ Search for posts
- ✅ Browse by category or tag
- ✅ Chat with AI about post content
- ✅ Edit your profile
- ✅ Upload featured images

---

## 📞 Need Help?

Check these files:
- **README.md** - Full documentation
- **TROUBLESHOOTING.md** - Common issues and solutions
- **FEATURE_ROADMAP.md** - Future expansion ideas
- **DEPLOYMENT.md** - Production deployment guide

---

**Good luck with your blog! 🚀**
