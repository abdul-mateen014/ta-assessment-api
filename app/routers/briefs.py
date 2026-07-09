from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.middleware.auth import get_current_candidate
from app.models.assessment_brief import AssessmentBrief
from app.schemas.brief import BriefRead

router = APIRouter(prefix="/api", tags=["briefs"])


@router.get("/brief", response_model=BriefRead)
def get_assessment_brief(candidate=Depends(get_current_candidate), db: Session = Depends(get_db)):
    brief = db.query(AssessmentBrief).filter(AssessmentBrief.role == candidate.applied_role).first()
    if brief is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Resource not found")
    return brief