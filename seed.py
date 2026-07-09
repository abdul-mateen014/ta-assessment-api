import hashlib

from app.database import Base, SessionLocal, engine
from app.models import AssessmentBrief, Candidate, ReviewerUser

def get_password_hash(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def seed_data() -> None:
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        candidate = db.query(Candidate).filter(Candidate.email == "alice@example.com").first()
        if candidate is None:
            candidate = Candidate(
                name="Alice Candidate",
                email="alice@example.com",
                city="Delhi",
                applied_role="Backend Developer",
                private_token="token_alice",
            )
            db.add(candidate)

        brief = db.query(AssessmentBrief).filter(AssessmentBrief.role == "Backend Developer").first()
        if brief is None:
            brief = AssessmentBrief(
                title="Backend Developer Assessment",
                role="Backend Developer",
                description="Build a reliable recruitment assessment backend.",
            )
            db.add(brief)

        hr_reviewer = db.query(ReviewerUser).filter(ReviewerUser.email == "hr@example.com").first()
        if hr_reviewer is None:
            hr_reviewer = ReviewerUser(
                name="Harsh HR",
                email="hr@example.com",
                password_hash=get_password_hash("hrpass123"),
                role="hr",
            )
            db.add(hr_reviewer)

        lead_reviewer = db.query(ReviewerUser).filter(ReviewerUser.email == "lead@example.com").first()
        if lead_reviewer is None:
            lead_reviewer = ReviewerUser(
                name="Lead Dev",
                email="lead@example.com",
                password_hash=get_password_hash("leadpass123"),
                role="lead_dev",
            )
            db.add(lead_reviewer)

        db.commit()
        print("Seed data ensured.")
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed_data()
