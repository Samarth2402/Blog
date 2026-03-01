"""
Database Reset Script
This will delete the database and recreate it fresh.
Use this if you're having profile-related errors.

Usage: python reset_database.py
"""

import os
import sys

def reset_database():
    print("🔄 Resetting database...")
    
    # Check if db.sqlite3 exists
    if os.path.exists('db.sqlite3'):
        print("📁 Found existing database, deleting...")
        os.remove('db.sqlite3')
        print("✅ Database deleted")
    else:
        print("ℹ️  No existing database found")
    
    # Delete migration files (except __init__.py)
    migrations_dir = 'blog/migrations'
    if os.path.exists(migrations_dir):
        print(f"📁 Cleaning migration files in {migrations_dir}...")
        for file in os.listdir(migrations_dir):
            if file.endswith('.py') and file != '__init__.py':
                filepath = os.path.join(migrations_dir, file)
                os.remove(filepath)
                print(f"  🗑️  Deleted {file}")
        print("✅ Migration files cleaned")
    
    print("\n" + "="*50)
    print("🎯 Next steps:")
    print("="*50)
    print("1. Run: python manage.py makemigrations")
    print("2. Run: python manage.py migrate")
    print("3. Run: python manage.py createsuperuser")
    print("4. Run: python manage.py runserver")
    print("="*50)
    print("\n✨ Database reset complete!")

if __name__ == "__main__":
    confirm = input("⚠️  This will DELETE your database. Continue? (yes/no): ")
    if confirm.lower() in ['yes', 'y']:
        reset_database()
    else:
        print("❌ Cancelled")
