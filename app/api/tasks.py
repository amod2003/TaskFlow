from datetime import datetime, timezone
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.auth.deps import get_current_user, manager_required
from app.db.dependencies import get_db
from app.models.enums import TaskStatus, UserRole
from app.models.project import Project
from app.models.task import Task
from app.models.user import User
from app.schemas.task import TaskAssign, TaskCreate, TaskResponse, TaskStatusUpdate, TaskUpdate

router = APIRouter(prefix="/tasks", tags=["tasks"])

# Status forward-only progression for members
_STATUS_ORDER = [TaskStatus.TODO, TaskStatus.IN_PROGRESS, TaskStatus.IN_REVIEW, TaskStatus.DONE]


def _get_task_or_404(task_id: int, db: Session) -> Task:
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    return task


def _get_project_or_404(project_id: int, db: Session) -> Project:
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")
    return project


# NOTE: /my-tasks must be declared BEFORE /{id} to avoid FastAPI matching "my-tasks" as an integer
@router.get("/my-tasks", response_model=List[TaskResponse])
def get_my_tasks(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return db.query(Task).filter(Task.assigned_to == current_user.id).all()


@router.post("", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
def create_task(
    body: TaskCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(manager_required),
):
    project = _get_project_or_404(body.project_id, db)

    if body.assigned_to is not None:
        assignee = db.query(User).filter(User.id == body.assigned_to).first()
        if not assignee:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Assigned user not found")
        if assignee not in project.members:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Assigned user is not a member of this project",
            )

    task = Task(
        title=body.title,
        description=body.description,
        project_id=body.project_id,
        assigned_to=body.assigned_to,
        created_by=current_user.id,
        status=body.status,
        priority=body.priority,
        due_date=body.due_date,
        tags=body.tags,
    )
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


@router.get("/{task_id}", response_model=TaskResponse)
def get_task(
    task_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return _get_task_or_404(task_id, db)


@router.put("/{task_id}", response_model=TaskResponse)
def update_task(
    task_id: int,
    body: TaskUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(manager_required),
):
    task = _get_task_or_404(task_id, db)

    for field, value in body.model_dump(exclude_unset=True).items():
        setattr(task, field, value)

    db.commit()
    db.refresh(task)
    return task


@router.patch("/{task_id}/status", response_model=TaskResponse)
def update_task_status(
    task_id: int,
    body: TaskStatusUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    task = _get_task_or_404(task_id, db)

    # Admins and Managers can set any status; Members must follow forward-only progression
    if current_user.role == UserRole.MEMBER:
        current_idx = _STATUS_ORDER.index(task.status)
        new_idx = _STATUS_ORDER.index(body.status)
        if new_idx != current_idx + 1:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Status can only move forward: {task.status.value} → {_STATUS_ORDER[current_idx + 1].value if current_idx + 1 < len(_STATUS_ORDER) else 'already at done'}",
            )

    task.status = body.status
    if body.status == TaskStatus.DONE:
        task.updated_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(task)
    return task


@router.patch("/{task_id}/assign", response_model=TaskResponse)
def assign_task(
    task_id: int,
    body: TaskAssign,
    db: Session = Depends(get_db),
    _: User = Depends(manager_required),
):
    task = _get_task_or_404(task_id, db)

    if body.user_id is None:
        task.assigned_to = None
    else:
        project = _get_project_or_404(task.project_id, db)
        assignee = db.query(User).filter(User.id == body.user_id).first()
        if not assignee:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
        if assignee not in project.members:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User is not a member of this project",
            )
        task.assigned_to = body.user_id

    db.commit()
    db.refresh(task)
    return task


@router.delete("/{task_id}", status_code=status.HTTP_200_OK)
def delete_task(
    task_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(manager_required),
):
    task = _get_task_or_404(task_id, db)
    db.delete(task)
    db.commit()
    return {"message": "Task deleted"}
