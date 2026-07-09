from pydantic import BaseModel, ConfigDict


class ReviewerLoginRequest(BaseModel):
    email: str
    password: str


class ReviewerRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: str
    role: str


class ReviewerTokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    reviewer: ReviewerRead