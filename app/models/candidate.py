from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from app.database import Base


class Candidate(Base):
    __tablename__ = "candidates"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    city = Column(String, nullable=False)
    applied_role = Column(String, nullable=False)
    private_token = Column(String, unique=True, index=True, nullable=False)

    submissions = relationship("Submission", back_populates="candidate")