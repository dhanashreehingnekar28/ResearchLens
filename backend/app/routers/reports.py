import json
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import AuditLog, GeneratedReport, ResearchProject, ReviewHistory, User
from app.schemas import ReportActionRequest, ReportResponse, ReportUpdateRequest, ReviewHistoryResponse
from app.security import get_current_user
from app.services.pdf_service import generate_report_pdf

router = APIRouter(prefix="/reports", tags=["Reports"])


def _get_owned_report(db: Session, report_id: int, user: User) -> GeneratedReport:
    report = db.query(GeneratedReport).filter(GeneratedReport.id == report_id).first()
    if not report:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Report not found.")
    if report.user_id != user.id and user.role != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied.")
    return report


def _to_response(report: GeneratedReport) -> ReportResponse:
    return ReportResponse(
        id=report.id,
        project_id=report.project_id,
        user_id=report.user_id,
        title=report.title,
        report_content=json.loads(report.report_content),
        version=report.version,
        approval_status=report.approval_status,
        created_at=report.created_at,
        approved_at=report.approved_at,
        reviews=[ReviewHistoryResponse.model_validate(r) for r in report.reviews],
    )


@router.put("/{report_id}", response_model=ReportResponse)
def update_report(
    report_id: int,
    payload: ReportUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    report = _get_owned_report(db, report_id, current_user)
    if payload.title:
        report.title = payload.title.strip()[:500]
    report.report_content = json.dumps(payload.report_content, ensure_ascii=False)
    report.version += 1
    report.approval_status = "pending_review"
    report.approved_at = None

    db.add(
        ReviewHistory(
            report_id=report.id,
            reviewer_id=current_user.id,
            action="edited",
            comments=payload.comments or f"Edited report (v{report.version})",
        )
    )
    db.commit()
    db.refresh(report)
    return _to_response(report)


@router.post("/{report_id}/approve", response_model=ReportResponse)
def approve_report(
    report_id: int,
    payload: ReportActionRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    report = _get_owned_report(db, report_id, current_user)
    report.approval_status = "approved"
    report.approved_at = datetime.now(timezone.utc)

    project = db.query(ResearchProject).filter(ResearchProject.id == report.project_id).first()
    if project:
        project.status = "completed"
        project.current_stage = "Completed & Approved"

    db.add(
        ReviewHistory(
            report_id=report.id,
            reviewer_id=current_user.id,
            action="approved",
            comments=payload.comments or "Report approved by researcher.",
        )
    )
    db.add(AuditLog(user_id=current_user.id, action="report_approved", details=f"Report #{report.id}"))
    db.commit()
    db.refresh(report)
    return _to_response(report)


@router.post("/{report_id}/reject", response_model=ReportResponse)
def reject_report(
    report_id: int,
    payload: ReportActionRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    report = _get_owned_report(db, report_id, current_user)
    report.approval_status = "rejected"
    report.approved_at = None

    db.add(
        ReviewHistory(
            report_id=report.id,
            reviewer_id=current_user.id,
            action="rejected",
            comments=payload.comments or "Report rejected during review.",
        )
    )
    db.add(AuditLog(user_id=current_user.id, action="report_rejected", details=f"Report #{report.id}"))
    db.commit()
    db.refresh(report)
    return _to_response(report)


@router.get("/{report_id}/export")
def export_report_pdf(
    report_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    report = _get_owned_report(db, report_id, current_user)
    if report.approval_status != "approved":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only approved reports can be exported as PDF. Please review and approve the report first.",
        )
    content = json.loads(report.report_content)
    pdf_bytes = generate_report_pdf(report.title, content, report.version, report.approval_status)
    filename = f"research_brief_{report.project_id}_v{report.version}.pdf"
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
