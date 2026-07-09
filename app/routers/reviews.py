from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.middleware.auth import require_hr_role
from app.models.review import Review
from app.models.submission import Submission
from app.schemas.review import ReviewCreate, ReviewRead
from app.services.audit import add_audit_log

router = APIRouter(prefix="/api/submissions", tags=["reviews"])


@router.post("/{submission_id}/reviews", response_model=ReviewRead, status_code=status.HTTP_201_CREATED)
def create_review(
    submission_id: int,
    payload: ReviewCreate,
    request: Request,
    reviewer=Depends(require_hr_role),
    db: Session = Depends(get_db),
):
    submission = db.query(Submission).filter(Submission.id == submission_id).first()
    if submission is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Resource not found")

    if submission.review is not None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Submission already reviewed")

    review = Review(
        submission_id=submission.id,
        reviewer_id=reviewer.id,
        score=payload.score,
        decision=payload.decision,
        private_note=payload.private_note,
    )
    submission.status = "scored"
    db.add(review)
    add_audit_log(
        db,
        action="SUBMISSION_REVIEW",
        actor_type="reviewer",
        actor_id=reviewer.email,
        target_type="submission",
        target_id=submission.id,
        changes={"score": payload.score, "decision": payload.decision, "status": "scored"},
        ip=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
    )
    db.commit()
    db.refresh(review)
    return review
    