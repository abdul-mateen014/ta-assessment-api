from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Text, UniqueConstraint, func
from sqlalchemy.orm import relationship
from app.database import Base


class Submission(Base):
    __tablename__ = "submissions"
    __table_args__ = (UniqueConstraint("candidate_id", "brief_id", name="uq_candidate_brief"),)

    id = Column(Integer, primary_key=True, index=True)
    candidate_id = Column(Integer, ForeignKey("candidates.id"), nullable=False)
    brief_id = Column(Integer, ForeignKey("assessment_briefs.id"), nullable=False)
    work_link = Column(String, nullable=False)
    file_ref = Column(String, nullable=False)
    time_taken = Column(Integer, nullable=False)
    notes = Column(Text, nullable=True)
    challenges = Column(Text, nullable=True)
    status = Column(String, nullable=False, default="pending")
    submitted_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    candidate = relationship("Candidate", back_populates="submissions")
    brief = relationship("AssessmentBrief", back_populates="submissions")
    review = relationship("Review", back_populates="submission", uselist=False, cascade="all, delete-orphan")