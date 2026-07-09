from datetime import datetime, timedelta, timezone
import hashlib
import hmac

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.config import get_settings
from app.database import get_db
from app.models.candidate import Candidate
from app.models.reviewer_user import ReviewerUser

settings = get_settings()
security = HTTPBearer(auto_error=False)


def _hash_value(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def hash_password(password: str) -> str:
    return _hash_value(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return hmac.compare_digest(_hash_value(plain_password), hashed_password)


def create_access_token(subject: str, role: str, expires_minutes: int | None = None) -> str:
    expire_delta = timedelta(minutes=expires_minutes or settings.jwt_expire_minutes)
    payload = {
        "sub": subject,
        "role": role,
        "exp": datetime.now(timezone.utc) + expire_delta,
    }
    return jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)


def _get_token(credentials: HTTPAuthorizationCredentials | None):
    if credentials is None or not credentials.credentials:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
    return credentials.credentials


def get_current_candidate(
    credentials: HTTPAuthorizationCredentials | None = Depends(security),
    db: Session = Depends(get_db),
):
    token = _get_token(credentials)
    candidate = db.query(Candidate).filter(Candidate.private_token == token).first()
    if candidate is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid candidate token")
    return candidate


def get_current_reviewer(
    credentials: HTTPAuthorizationCredentials | None = Depends(security),
    db: Session = Depends(get_db),
):
    token = _get_token(credentials)
    try:
        payload = jwt.decode(token, settings.jwt_secret, algorithms=[settings.jwt_algorithm])
    except jwt.PyJWTError as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid reviewer token") from exc

    email = payload.get("sub")
    if not email:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid reviewer token")

    reviewer = db.query(ReviewerUser).filter(ReviewerUser.email == email).first()
    if reviewer is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid reviewer token")
    return reviewer


def require_hr_role(reviewer=Depends(get_current_reviewer)):
    if reviewer.role.lower() != "hr":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden: HR role required")
    return reviewer