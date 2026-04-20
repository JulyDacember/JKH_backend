from datetime import datetime

from pydantic import BaseModel


class ActivityItem(BaseModel):
    id: str
    type: str
    status: str
    message: str
    created_at: datetime


class ActivitiesResponse(BaseModel):
    data: list[ActivityItem]
