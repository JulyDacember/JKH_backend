from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.models import Activity, User
from app.db.session import get_db
from app.schemas.activity import ActivitiesResponse, ActivityItem

router = APIRouter(prefix="/activities", tags=["activities"])


@router.get("/recent", response_model=ActivitiesResponse)
def recent_activities(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> ActivitiesResponse:
    rows = db.scalars(
        select(Activity).where(Activity.user_id == current_user.id).order_by(Activity.created_at.desc()).limit(20)
    ).all()
    return ActivitiesResponse(
        data=[
            ActivityItem(
                id=str(row.id),
                type=row.type,
                status=row.status,
                message=f"{row.title}: {row.description}",
                created_at=row.created_at,
            )
            for row in rows
        ]
    )
