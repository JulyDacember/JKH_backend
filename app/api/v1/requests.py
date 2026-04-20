import uuid

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, require_admin
from app.core.errors import not_found, validation_error
from app.db.models import MaintenanceRequest, User
from app.db.session import get_db
from app.schemas.request import RequestCreate, RequestItem, RequestsResponse, RequestStatusUpdate

router = APIRouter(prefix="/requests", tags=["requests"])


@router.get("", response_model=RequestsResponse)
def list_requests(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> RequestsResponse:
    query = select(MaintenanceRequest)
    if current_user.role != "admin":
        query = query.where(MaintenanceRequest.user_id == current_user.id)
    rows = db.scalars(query.order_by(MaintenanceRequest.created_at.desc())).all()
    return RequestsResponse(
        data=[
            RequestItem(
                id=str(row.id),
                title=row.title,
                description=row.description,
                status=row.status,
                created_at=row.created_at,
            )
            for row in rows
        ]
    )


@router.post("")
def create_request(
    payload: RequestCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)
) -> dict:
    row = MaintenanceRequest(user_id=current_user.id, title=payload.title, description=payload.description)
    db.add(row)
    db.commit()
    db.refresh(row)
    return {"data": {"id": str(row.id)}}


@router.patch("/{request_id}/status")
def update_request_status(
    request_id: str,
    payload: RequestStatusUpdate,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> dict:
    try:
        request_uuid = uuid.UUID(request_id)
    except ValueError:
        raise validation_error("Invalid request id")
    row = db.scalar(select(MaintenanceRequest).where(MaintenanceRequest.id == request_uuid))
    if not row:
        raise not_found("Request not found")
    row.status = payload.status
    db.commit()
    return {"data": {"id": str(row.id), "status": row.status}}
