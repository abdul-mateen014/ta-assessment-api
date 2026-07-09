from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.middleware.auth import create_access_token, verify_password
from app.models.reviewer_user import ReviewerUser
from app.schemas.auth import ReviewerLoginRequest, ReviewerRead, ReviewerTokenResponse

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/login", response_model=ReviewerTokenResponse)
def login_reviewer(payload: ReviewerLoginRequest, db: Session = Depends(get_db)):
    reviewer = db.query(ReviewerUser).filter(ReviewerUser.email == payload.email).first()
    if reviewer is None or not verify_password(payload.password, reviewer.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid reviewer credentials")

    token = create_access_token(subject=reviewer.email, role=reviewer.role)
    return ReviewerTokenResponse(access_token=token, reviewer=ReviewerRead.model_validate(reviewer))