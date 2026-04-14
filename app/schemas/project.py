from datetime import date, datetime
from typing import List, Optional

from pydantic import BaseModel

from app.models.enums import ProjectStatus
from app.schemas.user import UserResponse


class ProjectCreate(BaseModel):
    title: str
    description: Optional[str] = None
    category_id: int
    status: ProjectStatus = ProjectStatus.ACTIVE
    deadline: Optional[date] = None


class ProjectUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    category_id: Optional[int] = None
    status: Optional[ProjectStatus] = None
    deadline: Optional[date] = None


class ProjectMemberAdd(BaseModel):
    user_id: int


class ProjectResponse(BaseModel):
    id: int
    title: str
    description: Optional[str]
    category_id: int
    created_by: int
    status: ProjectStatus
    deadline: Optional[date]
    created_at: datetime
    updated_at: datetime
    members: List[UserResponse] = []

    model_config = {"from_attributes": True}
