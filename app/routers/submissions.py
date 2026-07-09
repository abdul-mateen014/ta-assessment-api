from datetime import datetime

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.middleware.auth import get_current_candidate, require_hr_role
from app.models.assessment_brief import AssessmentBrief
from app.models.candidate import Candidate
from app.models.review import Review
from app.models.submission import Submission
from app.schemas.submission import SubmissionCreate, SubmissionListItem
from app.services.audit import add_audit_log
from app.services.background import process_submission

router = APIRouter(prefix="/api/submissions", tags=["submissions"])


def _serialize_submission(submission: Submission):
    return {
        "id": submission.id,
        "status": submission.status,
        "work_link": submission.work_link,
        "file_ref": submission.file_ref,
        "time_taken": submission.time_taken,
        "notes": submission.notes,
        "challenges": submission.challenges,
        "submitted_at": submission.submitted_at,
        "candidate": {
            "id": submission.candidate.id,
            "name": submission.candidate.name,
            "email": submission.candidate.email,
            "city": submission.candidate.city,
            "applied_role": submission.candidate.applied_role,
        },
        "brief": {
            "id": submission.brief.id,
            "title": submission.brief.title,
            "role": submission.brief.role,
        },
        "review": None
        if submission.review is None
        else {
            "id": submission.review.id,
            "reviewer_id": submission.review.reviewer_id,
            "score": submission.review.score,
            "decision": submission.review.decision,
            "private_note": submission.review.private_note,
            "created_at": submission.review.created_at,
        },
    }


def _is_safe_file_ref(file_ref: str) -> bool:
    forbidden = ("..", "/", "\\")
    return not any(part in file_ref for part in forbidden)


@router.post("", response_model=SubmissionListItem, status_code=status.HTTP_201_CREATED)
def create_submission(
    payload: SubmissionCreate,
    request: Request,
    background_tasks: BackgroundTasks,
    candidate: Candidate = Depends(get_current_candidate),
    db: Session = Depends(get_db),
):
    if not _is_safe_file_ref(payload.file_ref):
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Unsafe file reference")

    brief = db.query(AssessmentBrief).filter(AssessmentBrief.role == candidate.applied_role).first()
    if brief is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Resource not found")

    existing = (
        db.query(Submission)
        .filter(Submission.candidate_id == candidate.id, Submission.brief_id == brief.id)
        .first()
    )
    if existing is not None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Already submitted for this brief")

    submission = Submission(
        candidate_id=candidate.id,
        brief_id=brief.id,
        work_link=str(payload.work_link),
        file_ref=payload.file_ref,
        time_taken=payload.time_taken,
        notes=payload.notes,
        challenges=payload.challenges,
        status="pending",
    )
    db.add(submission)
    db.flush()
    add_audit_log(
        db,
        action="SUBMISSION_CREATE",
        actor_type="candidate",
        actor_id=candidate.private_token,
        target_type="submission",
        target_id=submission.id,
        changes={
            "work_link": submission.work_link,
            "file_ref": submission.file_ref,
            "status": submission.status,
        },
        ip=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
    )
    db.commit()
    db.refresh(submission)

    background_tasks.add_task(process_submission, submission.id)
    return _serialize_submission(submission)


@router.get("", response_model=list[SubmissionListItem])
def list_submissions(
    role: str | None = None,
    status_filter: str | None = None,
    score_min: int | None = None,
    score_max: int | None = None,
    city: str | None = None,
    submitted_from: datetime | None = None,
    submitted_to: datetime | None = None,
    reviewer=Depends(require_hr_role),
    db: Session = Depends(get_db),
):
    query = (
        db.query(Submission)
        .options(joinedload(Submission.candidate), joinedload(Submission.brief), joinedload(Submission.review))
        .join(Submission.candidate)
        .join(Submission.brief)
        .outerjoin(Submission.review)
    )

    if role:
        query = query.filter(Candidate.applied_role == role)
    if status_filter:
        query = query.filter(Submission.status == status_filter)
    if city:
        query = query.filter(Candidate.city == city)
    if submitted_from:
        query = query.filter(Submission.submitted_at >= submitted_from)
    if submitted_to:
        query = query.filter(Submission.submitted_at <= submitted_to)
    if score_min is not None:
        query = query.filter(Review.score >= score_min)
    if score_max is not None:
        query = query.filter(Review.score <= score_max)

    submissions = query.order_by(Submission.submitted_at.desc()).all()
    return [_serialize_submission(submission) for submission in submissions]