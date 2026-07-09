from sqlalchemy import Column, Integer, String, Text
from sqlalchemy.orm import relationship
from app.database import Base


class AssessmentBrief(Base):
    __tablename__ = "assessment_briefs"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    role = Column(String, unique=True, index=True, nullable=False)
    description = Column(Text, nullable=False)

    submissions = relationship("Submission", back_populates="brief")

