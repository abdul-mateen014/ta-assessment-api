from pydantic import BaseModel, ConfigDict, Field


class ReviewCreate(BaseModel):
    score: int = Field(ge=0, le=100)
    decision: str
    private_note: str | None = None


class ReviewRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    submission_id: int
    reviewer_id: int
    score: int
    decision: str
    private_note: str | None = None