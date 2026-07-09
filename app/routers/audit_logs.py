from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.middleware.auth import require_hr_role
from app.models.audit_log import AuditLog
from app.schemas.audit import AuditLogRead

router = APIRouter(prefix="/api", tags=["audit-logs"])


@router.get("/audit-logs", response_model=list[AuditLogRead])
def list_audit_logs(reviewer=Depends(require_hr_role), db: Session = Depends(get_db)):
    logs = db.query(AuditLog).order_by(AuditLog.created_at.desc()).all()
    return logs