import json
from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.agents.pipeline import execute_research_pipeline
from app.database import get_db
from app.models import (
    AuditLog,
    GeneratedReport,
    ResearchClaim,
    ResearchProject,
    ResearchTask,
    Source,
    User,
)
from app.schemas import (
    ClaimResponse,
    ReportResponse,
    ResearchCreateRequest,
    ResearchProjectResponse,
    ResearchTaskResponse,
    ReviewHistoryResponse,
    SourceResponse,
)
from app.security import get_current_user

router = APIRouter(prefix="/research", tags=["Research"])


def _get_owned_project(db: Session, project_id: int, user: User) -> ResearchProject:
    project = db.query(ResearchProject).filter(ResearchProject.id == project_id).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Research project not found.")
    if project.user_id != user.id and user.role != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied.")
    return project


def _enrich_project(db: Session, project: ResearchProject) -> ResearchProjectResponse:
    sources_count = db.query(Source).filter(Source.project_id == project.id).count()
    claims_count = db.query(ResearchClaim).filter(ResearchClaim.project_id == project.id).count()
    verified_claims_count = (
        db.query(ResearchClaim)
        .filter(ResearchClaim.project_id == project.id, ResearchClaim.verification_status == "Verified")
        .count()
    )
    has_report = db.query(GeneratedReport).filter(GeneratedReport.project_id == project.id).first() is not None
    return ResearchProjectResponse(
        id=project.id,
        user_id=project.user_id,
        title=project.title,
        research_topic=project.research_topic,
        geography=project.geography,
        research_period=project.research_period,
        research_questions=project.research_questions,
        research_depth=project.research_depth,
        status=project.status,
        current_stage=project.current_stage,
        error_message=project.error_message,
        created_at=project.created_at,
        updated_at=project.updated_at,
        sources_count=sources_count,
        claims_count=claims_count,
        verified_claims_count=verified_claims_count,
        has_report=has_report,
    )


@router.post("", response_model=ResearchProjectResponse, status_code=status.HTTP_201_CREATED)
def create_research(
    payload: ResearchCreateRequest,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    title = (payload.title or f"{payload.research_topic} ({payload.geography})").strip()[:255]
    project = ResearchProject(
        user_id=current_user.id,
        title=title,
        research_topic=payload.research_topic.strip(),
        geography=payload.geography.strip(),
        research_period=payload.research_period.strip(),
        research_questions=payload.research_questions.strip() if payload.research_questions else None,
        research_depth=payload.research_depth,
        status="pending",
        current_stage="Research Coordinator: Queued",
    )
    db.add(project)
    db.commit()
    db.refresh(project)

    db.add(AuditLog(user_id=current_user.id, action="research_created", details=f"Project #{project.id}: {title}"))
    db.commit()

    background_tasks.add_task(execute_research_pipeline, project.id)
    return _enrich_project(db, project)


@router.get("", response_model=list[ResearchProjectResponse])
def list_research(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    projects = (
        db.query(ResearchProject)
        .filter(ResearchProject.user_id == current_user.id)
        .order_by(ResearchProject.created_at.desc())
        .all()
    )
    return [_enrich_project(db, p) for p in projects]


@router.get("/{project_id}", response_model=ResearchProjectResponse)
def get_research(project_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    project = _get_owned_project(db, project_id, current_user)
    return _enrich_project(db, project)


@router.delete("/{project_id}", response_model=dict)
def delete_research(project_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    project = _get_owned_project(db, project_id, current_user)
    db.delete(project)
    db.commit()
    return {"message": "Research project deleted."}


@router.post("/{project_id}/retry", response_model=ResearchProjectResponse)
def retry_research(
    project_id: int,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    project = _get_owned_project(db, project_id, current_user)
    project.status = "pending"
    project.current_stage = "Research Coordinator: Retrying"
    project.error_message = None
    db.commit()
    background_tasks.add_task(execute_research_pipeline, project.id)
    return _enrich_project(db, project)


@router.get("/{project_id}/status", response_model=dict)
def get_research_status(project_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    project = _get_owned_project(db, project_id, current_user)
    tasks = (
        db.query(ResearchTask)
        .filter(ResearchTask.project_id == project.id)
        .order_by(ResearchTask.id.asc())
        .all()
    )
    sources_count = db.query(Source).filter(Source.project_id == project.id).count()
    claims = db.query(ResearchClaim).filter(ResearchClaim.project_id == project.id).all()
    verified_count = sum(1 for c in claims if c.verification_status == "Verified")
    flagged_count = sum(1 for c in claims if c.verification_status in ("Needs Review", "Conflicting", "Unverified"))

    return {
        "project": _enrich_project(db, project),
        "tasks": [ResearchTaskResponse.model_validate(t) for t in tasks],
        "metrics": {
            "sources_collected": sources_count,
            "claims_extracted": len(claims),
            "verified_claims": verified_count,
            "flagged_claims": flagged_count,
        },
    }


@router.get("/{project_id}/sources", response_model=list[SourceResponse])
def get_research_sources(project_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    project = _get_owned_project(db, project_id, current_user)
    return db.query(Source).filter(Source.project_id == project.id).order_by(Source.id.asc()).all()


@router.get("/{project_id}/claims", response_model=list[ClaimResponse])
def get_research_claims(project_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    project = _get_owned_project(db, project_id, current_user)
    claims = db.query(ResearchClaim).filter(ResearchClaim.project_id == project.id).order_by(ResearchClaim.id.asc()).all()
    sources = {s.id: s for s in db.query(Source).filter(Source.project_id == project.id).all()}

    results: list[ClaimResponse] = []
    for c in claims:
        src = sources.get(c.source_id) if c.source_id else None
        results.append(
            ClaimResponse(
                id=c.id,
                project_id=c.project_id,
                claim_text=c.claim_text,
                numerical_value=c.numerical_value,
                unit=c.unit,
                currency=c.currency,
                geographic_scope=c.geographic_scope,
                reporting_period=c.reporting_period,
                source_id=c.source_id,
                supporting_excerpt=c.supporting_excerpt,
                verification_status=c.verification_status,
                verification_notes=c.verification_notes,
                extraction_timestamp=c.extraction_timestamp,
                source_title=src.source_title if src else None,
                source_url=src.source_url if src else None,
                publisher=src.publisher if src else None,
                publication_date=src.publication_date if src else None,
            )
        )
    return results


@router.get("/{project_id}/report", response_model=ReportResponse)
def get_project_report(project_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    project = _get_owned_project(db, project_id, current_user)
    report = (
        db.query(GeneratedReport)
        .filter(GeneratedReport.project_id == project.id)
        .order_by(GeneratedReport.version.desc())
        .first()
    )
    if not report:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No report generated yet for this project.")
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
