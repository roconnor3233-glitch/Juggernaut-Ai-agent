"""
Script to create an initial admin user.
"""
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from sqlalchemy.orm import Session
from api.models.database import Base
from api.models.user import User, UserRole
from utils.auth import get_password_hash
from utils.database import engine, SessionLocal

def create_admin_user():
    """Create initial admin user."""
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    
    try:
        # Check if admin already exists
        existing_admin = db.query(User).filter(User.email == "admin@juggernaut.com").first()
        if existing_admin:
            print("Admin user already exists!")
            return
        
        # Create admin user
        admin_user = User(
            email="admin@juggernaut.com",
            username="admin",
            hashed_password=get_password_hash("Admin123!"),
            full_name="System Administrator",
            role=UserRole.ADMIN,
            is_active=True,
            is_verified=True
        )
        
        db.add(admin_user)
        db.commit()
        db.refresh(admin_user)
        
        print("✅ Admin user created successfully!")
        print(f"   Email: admin@juggernaut.com")
        print(f"   Password: Admin123!")
        print(f"   Role: {admin_user.role.value}")
        
    except Exception as e:
        print(f"❌ Error creating admin user: {str(e)}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    create_admin_user()

# Made with Bob
