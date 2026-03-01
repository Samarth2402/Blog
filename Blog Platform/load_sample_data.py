"""
Sample Data Loader for BlogHub
Run this script to populate the database with sample data for testing.

Usage: python manage.py shell < load_sample_data.py
"""

from django.contrib.auth.models import User
from blog.models import Category, Tag, Post, Comment, Profile
from django.utils.text import slugify
import random

print("🚀 Loading sample data...")

# Create categories
categories_data = [
    {"name": "Technology", "description": "Latest tech trends, programming, and innovations"},
    {"name": "Lifestyle", "description": "Health, fitness, and life advice"},
    {"name": "Travel", "description": "Travel guides and destination reviews"},
    {"name": "Food & Cooking", "description": "Recipes, cooking tips, and food culture"},
    {"name": "Business", "description": "Entrepreneurship, startups, and business strategies"},
    {"name": "Science", "description": "Scientific discoveries and research"},
    {"name": "Arts & Culture", "description": "Music, movies, books, and cultural commentary"},
    {"name": "Sports", "description": "Sports news, analysis, and commentary"},
]

print("Creating categories...")
for cat_data in categories_data:
    Category.objects.get_or_create(
        name=cat_data["name"],
        defaults={
            "slug": slugify(cat_data["name"]),
            "description": cat_data["description"]
        }
    )
print(f"✅ Created {len(categories_data)} categories")

# Create tags
tags_list = [
    "Python", "JavaScript", "Django", "React", "AI", "Machine Learning",
    "Web Development", "Mobile Apps", "Cloud Computing", "DevOps",
    "Photography", "Fitness", "Nutrition", "Meditation", "Productivity",
    "Startups", "Marketing", "Finance", "Remote Work", "Leadership",
    "Climate Change", "Space", "Biology", "Physics", "Mathematics",
    "Writing", "Reading", "Movies", "Music", "Art"
]

print("Creating tags...")
for tag_name in tags_list:
    Tag.objects.get_or_create(
        name=tag_name,
        defaults={"slug": slugify(tag_name)}
    )
print(f"✅ Created {len(tags_list)} tags")

# Create sample users
print("Creating sample users...")
sample_users = [
    {"username": "john_doe", "email": "john@example.com", "first_name": "John", "last_name": "Doe"},
    {"username": "jane_smith", "email": "jane@example.com", "first_name": "Jane", "last_name": "Smith"},
    {"username": "tech_guru", "email": "guru@example.com", "first_name": "Tech", "last_name": "Guru"},
    {"username": "travel_blogger", "email": "travel@example.com", "first_name": "Travel", "last_name": "Blogger"},
]

users = []
for user_data in sample_users:
    user, created = User.objects.get_or_create(
        username=user_data["username"],
        defaults={
            "email": user_data["email"],
            "first_name": user_data["first_name"],
            "last_name": user_data["last_name"],
        }
    )
    if created:
        user.set_password("password123")  # Default password for demo
        user.save()
    users.append(user)
print(f"✅ Created {len(sample_users)} users")

# Create sample posts
print("Creating sample posts...")
sample_posts = [
    {
        "title": "Getting Started with Django in 2024",
        "content": """Django is a high-level Python web framework that encourages rapid development and clean, pragmatic design. In this comprehensive guide, we'll explore how to get started with Django in 2024.

## Why Django?

Django has been a popular choice for web development for many years. It comes with many built-in features that make development faster and more secure. Some key benefits include:

- Rapid development with batteries included
- Robust security features
- Scalable architecture
- Large community support
- Excellent documentation

## Getting Started

First, you'll need to install Django using pip:

```python
pip install django
```

Then create a new project:

```python
django-admin startproject myproject
```

## Building Your First App

Django uses the concept of "apps" to organize code. Each app handles a specific functionality of your website. To create an app:

```python
python manage.py startapp myapp
```

## Conclusion

Django is an excellent framework for building web applications of any size. Its comprehensive feature set and active community make it a great choice for both beginners and experienced developers.""",
        "excerpt": "A comprehensive guide to getting started with Django web framework in 2024.",
        "category": "Technology",
        "tags": ["Python", "Django", "Web Development"],
    },
    {
        "title": "10 Productivity Hacks for Remote Workers",
        "content": """Working remotely has become the new normal, but staying productive can be challenging. Here are 10 proven productivity hacks to help you thrive in your remote work environment.

## 1. Create a Dedicated Workspace

Having a specific area for work helps your brain switch into "work mode" when you sit down. It doesn't have to be a separate room, but it should be a space that's primarily for work.

## 2. Set Clear Boundaries

Establish work hours and communicate them to your family or roommates. This helps prevent interruptions and ensures you have uninterrupted focus time.

## 3. Use Time Blocking

Schedule specific blocks of time for different types of tasks. For example:
- 9-11 AM: Deep work on important projects
- 11-12 PM: Meetings and calls
- 2-4 PM: Administrative tasks and emails

## 4. Take Regular Breaks

The Pomodoro Technique (25 minutes of work followed by a 5-minute break) can help maintain focus and prevent burnout.

## 5. Stay Connected

Regular video calls with colleagues help combat isolation and maintain team cohesion.

## Conclusion

Remote work offers incredible flexibility, but it requires discipline and the right strategies to be truly productive. Implement these hacks gradually and find what works best for you.""",
        "excerpt": "Boost your remote work productivity with these 10 actionable hacks.",
        "category": "Lifestyle",
        "tags": ["Productivity", "Remote Work", "Lifestyle"],
    },
    {
        "title": "The Future of Artificial Intelligence in Healthcare",
        "content": """Artificial Intelligence is revolutionizing healthcare in unprecedented ways. From diagnosis to treatment, AI is making healthcare more accurate, efficient, and accessible.

## Current Applications

AI is already being used in various healthcare applications:

### Medical Imaging
AI algorithms can now detect diseases from medical images with accuracy comparable to or exceeding human experts. This includes:
- Cancer detection in radiology scans
- Retinal disease diagnosis
- Skin cancer identification

### Drug Discovery
Machine learning models are accelerating drug discovery by:
- Predicting molecular properties
- Identifying potential drug candidates
- Optimizing clinical trial designs

### Personalized Treatment
AI enables personalized medicine by analyzing patient data to:
- Predict treatment outcomes
- Customize treatment plans
- Identify risk factors

## Challenges and Ethical Considerations

While AI in healthcare shows great promise, several challenges remain:
- Data privacy and security
- Bias in AI algorithms
- Regulatory approval processes
- Integration with existing systems
- Cost and accessibility

## The Road Ahead

The future of AI in healthcare looks bright. As technology advances and more data becomes available, we can expect even more innovative applications that will improve patient outcomes and reduce healthcare costs.

The key is to develop these technologies responsibly, with patient safety and ethical considerations at the forefront.""",
        "excerpt": "Exploring how AI is transforming healthcare and what the future holds.",
        "category": "Science",
        "tags": ["AI", "Machine Learning", "Healthcare"],
    },
    {
        "title": "Essential Travel Tips for Your First Solo Trip",
        "content": """Planning your first solo trip can be both exciting and nerve-wracking. Here's everything you need to know to make your adventure safe and memorable.

## Planning Your Trip

### Choose Your Destination Wisely
For your first solo trip, consider:
- Destinations known for being solo-traveler friendly
- Places with good infrastructure
- Countries where you speak the language or English is common
- Your budget and comfort level

### Research Thoroughly
- Read travel blogs and forums
- Join solo travel groups on social media
- Check government travel advisories
- Understand local customs and laws

## Safety First

### Stay Connected
- Share your itinerary with family/friends
- Check in regularly
- Keep important numbers saved offline
- Have a backup phone battery

### Trust Your Instincts
If something doesn't feel right, it probably isn't. Don't be afraid to:
- Change your plans
- Leave a situation
- Ask for help

## Making the Most of Solo Travel

Solo travel offers unique opportunities:
- Complete freedom over your schedule
- Opportunity to meet locals and other travelers
- Time for self-reflection
- Building confidence and independence

## Conclusion

Solo travel is one of the most rewarding experiences you can have. With proper planning and an open mind, you'll create memories that last a lifetime.""",
        "excerpt": "Everything you need to know for a successful first solo travel adventure.",
        "category": "Travel",
        "tags": ["Travel", "Solo Travel", "Adventure"],
    },
    {
        "title": "Introduction to Machine Learning for Beginners",
        "content": """Machine Learning is one of the most exciting fields in technology today. This beginner-friendly guide will help you understand the basics and get started.

## What is Machine Learning?

Machine Learning is a subset of artificial intelligence that enables computers to learn and improve from experience without being explicitly programmed.

## Types of Machine Learning

### 1. Supervised Learning
The algorithm learns from labeled training data to make predictions:
- Classification (categorizing data)
- Regression (predicting continuous values)

### 2. Unsupervised Learning
The algorithm finds patterns in unlabeled data:
- Clustering (grouping similar items)
- Dimensionality reduction

### 3. Reinforcement Learning
The algorithm learns through trial and error:
- Game playing
- Robotics
- Autonomous vehicles

## Getting Started

### Prerequisites
- Basic Python programming
- Understanding of statistics
- Linear algebra basics

### Essential Tools
- Python libraries: NumPy, Pandas, Scikit-learn
- Jupyter Notebooks
- TensorFlow or PyTorch (for deep learning)

## Your First ML Project

Start with a simple project like:
1. Iris flower classification
2. Housing price prediction
3. Handwritten digit recognition

## Learning Resources

- Online courses (Coursera, edX)
- Books (Hands-On Machine Learning, Pattern Recognition)
- Practice platforms (Kaggle, Google Colab)

## Conclusion

Machine Learning is a vast field, but anyone can learn it with dedication and the right resources. Start small, practice regularly, and don't be afraid to experiment!""",
        "excerpt": "A beginner's guide to understanding and starting with machine learning.",
        "category": "Technology",
        "tags": ["Machine Learning", "AI", "Python"],
    },
]

categories = {cat.name: cat for cat in Category.objects.all()}
all_tags = list(Tag.objects.all())

for i, post_data in enumerate(sample_posts):
    author = users[i % len(users)]
    category = categories.get(post_data["category"])
    
    post, created = Post.objects.get_or_create(
        title=post_data["title"],
        defaults={
            "slug": slugify(post_data["title"]),
            "author": author,
            "content": post_data["content"],
            "excerpt": post_data["excerpt"],
            "category": category,
            "status": "published",
            "views": random.randint(50, 500),
        }
    )
    
    if created:
        # Add tags
        post_tags = [Tag.objects.get(name=tag_name) for tag_name in post_data["tags"]]
        post.tags.set(post_tags)
        
        # Add random comments
        for j in range(random.randint(2, 5)):
            commenter = users[random.randint(0, len(users)-1)]
            Comment.objects.create(
                post=post,
                author=commenter,
                content=f"Great post! This is really helpful information. I learned a lot from reading this.",
                approved=True
            )

print(f"✅ Created {len(sample_posts)} posts with comments")

print("""
🎉 Sample data loaded successfully!

You can now:
1. Visit http://localhost:8000 to see the blog
2. Login with any of these users:
   - Username: john_doe, Password: password123
   - Username: jane_smith, Password: password123
   - Username: tech_guru, Password: password123
   - Username: travel_blogger, Password: password123

3. Create more content or test features!
""")
