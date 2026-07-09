from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field, HttpUrl


class SubmissionCreate(BaseModel):
    work_link: HttpUrl
    file_ref: str = Field(min_length=1, max_length=255)
    time_taken: int = Field(gt=0)
    notes: str | None = None
    challenges: str | None = None


class SubmissionCandidateInfo(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: str
    city: str
    applied_role: str


class SubmissionBriefInfo(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    role: str


class SubmissionReviewInfo(BaseModel):
    id: int
    reviewer_id: int
    score: int
    decision: str
    private_note: str | None = None
    created_at: datetime | None = None


class SubmissionListItem(BaseModel):
    id: int
    status: str
    work_link: str
    file_ref: str
    time_taken: int
    notes: str | None = None
    challenges: str | None = None
    submitted_at: datetime | None = None
    candidate: SubmissionCandidateInfo
    brief: SubmissionBriefInfo
    review: SubmissionReviewInfo | None = None