from datetime import datetime

from pydantic import BaseModel


class RequestCreate(BaseModel):
    title: str
    description: str


class RequestStatusUpdate(BaseModel):
    status: str


class RequestItem(BaseModel):
    id: str
    title: str
    description: str
    status: str
    created_at: datetime


class RequestsResponse(BaseModel):
    data: list[RequestItem]
