# This file imports all models so Alembic can detect them for autogenerate.
# Import order: base → enums → models with no FKs → models with FKs.

from app.db.base_class import Base  # noqa: F401
from app.models.enums import ProjectStatus, TaskPriority, TaskStatus, UserRole  # noqa: F401
from app.models.user import User  # noqa: F401
from app.models.category import Category  # noqa: F401
from app.models.project import Project, project_members  # noqa: F401
from app.models.task import Task  # noqa: F401
from app.models.comment import Comment  # noqa: F401
