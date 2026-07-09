from sqlalchemy import Column, Integer, String, Text, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship
from app.database import Base


class Review(Base):
    __tablename__ = "reviews"
    __table_args__ = (UniqueConstraint("submission_id", name="uq_review_submission"),)

    id = Column(Integer, primary_key=True, index=True)
    submission_id = Column(Integer, ForeignKey("submissions.id"), nullable=False)
    reviewer_id = Column(Integer, ForeignKey("reviewer_users.id"), nullable=False)
    score = Column(Integer, nullable=False)
    decision = Column(String, nullable=False)
    private_note = Column(Text, nullable=True)

    submission = relationship("Submission", back_populates="review")
    reviewer = relationship("ReviewerUser", back_populates="reviews")