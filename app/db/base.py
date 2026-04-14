# This file imports all models so Alembic can detect them for autogenerate.
# Import order matters — enums first, then models with no FKs, then models with FKs.

from app.db.base_class import Base  # noqa: F401

# Models are imported here after they are created (filled in on models branch)
