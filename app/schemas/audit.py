from datetime import datetime
from pydantic import BaseModel, ConfigDict


class AuditLogRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    action: str
    actor_type: str
    actor_id: str
    target_type: str
    target_id: str
    changes: dict
    ip: str | None = None
    user_agent: str | None = None
    created_at: datetime | None = None
    