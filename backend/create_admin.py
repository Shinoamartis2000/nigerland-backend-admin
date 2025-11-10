#!/usr/bin/env python3
"""
Script to create the first admin user
Usage: python create_admin.py
"""
import sys
from database import SessionLocal
from models import Admin
from auth import get_password_hash

def create_admin():
    db = SessionLocal()
    
    try:
        # Check if admin already exists
        existing_admin = db.query(Admin).filter(Admin.username == 'admin').first()
        if existing_admin:
            print("Admin user 'admin' already exists!")
            print(f"Email: {existing_admin.email}")
            return
        
        # Create new admin
        username = input("Enter admin username (default: admin): ").strip() or "admin"
        email = input("Enter admin email (default: admin@nigerland.com): ").strip() or "admin@nigerland.com"
        password = input("Enter admin password (default: admin123): ").strip() or "admin123"
        full_name = input("Enter full name (default: System Administrator): ").strip() or "System Administrator"
        
        hashed_password = get_password_hash(password)
        
        new_admin = Admin(
            username=username,
            email=email,
            hashed_password=hashed_password,
            full_name=full_name,
            role="admin",
            is_active=1
        )
        
        db.add(new_admin)
        db.commit()
        db.refresh(new_admin)
        
        print("\n✅ Admin user created successfully!")
        print(f"Username: {username}")
        print(f"Email: {email}")
        print(f"Password: {password}")
        print("\nPlease save these credentials securely and change the password after first login.")
        
    except Exception as e:
        print(f"\n❌ Error creating admin: {str(e)}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    print("=" * 50)
    print("Nigerland Admin User Creator")
    print("=" * 50)
    create_admin()
