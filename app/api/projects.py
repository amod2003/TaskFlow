from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.auth.deps import get_current_user, manager_required
from app.db.dependencies import get_db
from app.models.category import Category
from app.models.enums import UserRole
from app.models.project import Project
from app.models.task import Task
from app.models.user import User
from app.schemas.project import ProjectCreate, ProjectMemberAdd, ProjectResponse, ProjectUpdate
from app.schemas.task import TaskResponse

router = APIRouter(prefix="/projects", tags=["projects"])


def _get_project_or_404(project_id: int, db: Session) -> Project:
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")
    return project


def _assert_creator(project: Project, user: User) -> None:
    if project.created_by != user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only the project creator can perform this action",
        )


@router.post("", response_model=ProjectResponse, status_code=status.HTTP_201_CREATED)
def create_project(
    body: ProjectCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(manager_required),
):
    if not db.query(Category).filter(Category.id == body.category_id).first():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")

    project = Project(
        title=body.title,
        description=body.description,
        category_id=body.category_id,
        created_by=current_user.id,
        status=body.status,
        deadline=body.deadline,
    )
    db.add(project)
    db.commit()
    db.refresh(project)
    return project


@router.get("", response_model=List[ProjectResponse])
def list_projects(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role in (UserRole.ADMIN, UserRole.MANAGER):
        return db.query(Project).all()
    # Members only see projects they belong to
    return current_user.projects


@router.get("/{project_id}", response_model=ProjectResponse)
def get_project(
    project_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return _get_project_or_404(project_id, db)


@router.put("/{project_id}", response_model=ProjectResponse)
def update_project(
    project_id: int,
    body: ProjectUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(manager_required),
):
    project = _get_project_or_404(project_id, db)
    _assert_creator(project, current_user)

    if body.category_id is not None:
        if not db.query(Category).filter(Category.id == body.category_id).first():
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")

    for field, value in body.model_dump(exclude_unset=True).items():
        setattr(project, field, value)

    db.commit()
    db.refresh(project)
    return project


@router.post("/{project_id}/members", response_model=ProjectResponse)
def add_member(
    project_id: int,
    body: ProjectMemberAdd,
    db: Session = Depends(get_db),
    current_user: User = Depends(manager_required),
):
    project = _get_project_or_404(project_id, db)
    _assert_creator(project, current_user)

    user = db.query(User).filter(User.id == body.user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    if user in project.members:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="User is already a member")

    project.members.append(user)
    db.commit()
    db.refresh(project)
    return project


@router.delete("/{project_id}/members/{user_id}", response_model=ProjectResponse)
def remove_member(
    project_id: int,
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(manager_required),
):
    project = _get_project_or_404(project_id, db)
    _assert_creator(project, current_user)

    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    if user not in project.members:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="User is not a member of this project")

    project.members.remove(user)
    db.commit()
    db.refresh(project)
    return project


@router.get("/{project_id}/tasks", response_model=List[TaskResponse])
def list_project_tasks(
    project_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    _get_project_or_404(project_id, db)
    return db.query(Task).filter(Task.project_id == project_id).all()
