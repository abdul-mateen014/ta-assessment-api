from app.database import SessionLocal
from app.models.submission import Submission
from app.services.audit import add_audit_log


def process_submission(submission_id: int):
    db = SessionLocal()
    try:
        submission = db.query(Submission).filter(Submission.id == submission_id).first()
        if submission is None:
            return

        submission.status = "under_review"
        add_audit_log(
            db,
            action="SUBMISSION_UPDATE",
            actor_type="system",
            actor_id="background",
            target_type="submission",
            target_id=submission.id,
            changes={"status": "under_review"},
        )
        db.commit()
    finally:
        db.close()