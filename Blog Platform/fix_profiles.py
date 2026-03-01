"""
Fix Existing User Profiles
This script creates profiles for users who don't have them.

Usage: python manage.py shell < fix_profiles.py
"""

from django.contrib.auth.models import User
from blog.models import Profile

print("🔍 Checking for users without profiles...")

users_without_profiles = []
for user in User.objects.all():
    try:
        profile = user.profile
        print(f"✅ {user.username} has a profile")
    except Profile.DoesNotExist:
        users_without_profiles.append(user)
        print(f"❌ {user.username} is missing a profile")

if users_without_profiles:
    print(f"\n📝 Creating profiles for {len(users_without_profiles)} users...")
    for user in users_without_profiles:
        Profile.objects.create(user=user)
        print(f"✅ Created profile for {user.username}")
    print("\n🎉 All profiles created successfully!")
else:
    print("\n✅ All users already have profiles!")

print("\n📊 Summary:")
print(f"Total users: {User.objects.count()}")
print(f"Total profiles: {Profile.objects.count()}")
