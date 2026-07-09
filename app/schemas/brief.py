from pydantic import BaseModel, ConfigDict


class BriefRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    role: str
    description: str