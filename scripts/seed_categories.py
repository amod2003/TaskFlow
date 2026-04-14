"""
Idempotent script to seed default project categories.
Safe to run multiple times — skips categories that already exist.

Usage:
    python scripts/seed_categories.py
"""
import sys
import os

# Allow running from the project root
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.db.session import SessionLocal
from app.models.category import Category

CATEGORIES = [
    {"name": "Web Development", "description": "Front-end and back-end web projects"},
    {"name": "Mobile Development", "description": "iOS, Android, and cross-platform apps"},
    {"name": "UI/UX Design", "description": "User interface and experience design"},
    {"name": "DevOps & Infrastructure", "description": "CI/CD, cloud, and infrastructure work"},
    {"name": "Data & Analytics", "description": "Data engineering, analysis, and BI"},
    {"name": "QA & Testing", "description": "Quality assurance and automated testing"},
]


def seed_categories():
    db = SessionLocal()
    created = 0
    skipped = 0
    try:
        for cat_data in CATEGORIES:
            existing = db.query(Category).filter(Category.name == cat_data["name"]).first()
            if existing:
                print(f"  [SKIP] {cat_data['name']}")
                skipped += 1
            else:
                category = Category(**cat_data)
                db.add(category)
                print(f"  [OK]   {cat_data['name']}")
                created += 1
        db.commit()
    finally:
        db.close()

    print(f"\nDone — {created} created, {skipped} skipped.")


if __name__ == "__main__":
    seed_categories()
