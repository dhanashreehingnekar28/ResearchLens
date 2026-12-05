from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import AuditLog, GeneratedReport, ResearchProject, User
from app.schemas import AdminUserStatusRequest, UserResponse
from app.security import get_current_admin

router = APIRouter(prefix="/admin", tags=["Administration"])


@router.get("/dashboard", response_model=dict)
def admin_dashboard(
    admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    total_users = db.query(User).count()
    active_users = db.query(User).filter(User.account_status == "active").count()
    total_projects = db.query(ResearchProject).count()
    completed_projects = db.query(ResearchProject).filter(ResearchProject.status == "completed").count()
    failed_projects = db.query(ResearchProject).filter(ResearchProject.status == "failed").count()
    reports_generated = db.query(GeneratedReport).count()
    pending_reviews = db.query(GeneratedReport).filter(GeneratedReport.approval_status == "pending_review").count()

    return {
        "total_users": total_users,
        "active_users": active_users,
        "total_projects": total_projects,
        "completed_projects": completed_projects,
        "failed_projects": failed_projects,
        "reports_generated": reports_generated,
        "pending_reviews": pending_reviews,
    }


@router.get("/users", response_model=list[UserResponse])
def list_users(
    admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    return db.query(User).order_by(User.created_at.desc()).all()


@router.patch("/users/{user_id}/status", response_model=UserResponse)
def update_user_status(
    user_id: int,
    payload: AdminUserStatusRequest,
    admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    if user_id == admin.id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot deactivate your own admin account.")
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")
    user.account_status = payload.account_status
    db.add(AuditLog(user_id=admin.id, action="admin_user_status_changed", details=f"User #{user.id} -> {payload.account_status}"))
    db.commit()
    db.refresh(user)
    return user


@router.get("/research", response_model=list[dict])
def list_all_research(
    admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    projects = db.query(ResearchProject).order_by(ResearchProject.created_at.desc()).limit(100).all()
    users = {u.id: u for u in db.query(User).all()}
    return [
        {
            "id": p.id,
            "title": p.title,
            "research_topic": p.research_topic,
            "geography": p.geography,
            "status": p.status,
            "current_stage": p.current_stage,
            "error_message": p.error_message,
            "owner_email": users[p.user_id].email if p.user_id in users else "unknown",
            "created_at": p.created_at,
        }
        for p in projects
    ]


@router.get("/activity", response_model=list[dict])
def list_activity(
    admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    logs = db.query(AuditLog).order_by(AuditLog.created_at.desc()).limit(50).all()
    return [
        {
            "id": l.id,
            "user_id": l.user_id,
            "action": l.action,
            "details": l.details,
            "created_at": l.created_at,
        }
        for l in logs
    ]
