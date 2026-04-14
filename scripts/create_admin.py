"""
Idempotent script to create the default admin user.
Safe to run multiple times — skips creation if admin already exists.

Usage:
    python scripts/create_admin.py
"""
import sys
import os

# Allow running from the project root
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.db.session import SessionLocal
from app.models.enums import UserRole
from app.models.user import User
from app.services.auth_service import hash_password

ADMIN_EMAIL = "admin@taskflow.com"
ADMIN_PASSWORD = "admin123"
ADMIN_NAME = "Admin"


def create_admin():
    db = SessionLocal()
    try:
        existing = db.query(User).filter(User.email == ADMIN_EMAIL).first()
        if existing:
            print(f"[SKIP] Admin user already exists: {ADMIN_EMAIL}")
            return

        admin = User(
            name=ADMIN_NAME,
            email=ADMIN_EMAIL,
            hashed_password=hash_password(ADMIN_PASSWORD),
            role=UserRole.ADMIN,
            is_active=True,
        )
        db.add(admin)
        db.commit()
        print(f"[OK] Admin user created: {ADMIN_EMAIL}")
    finally:
        db.close()


if __name__ == "__main__":
    create_admin()
