import base64

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.config import settings
from app.core.errors import validation_error
from app.db.models import Meter, User
from app.db.session import get_db
from app.schemas.meter import MetersResponse, MeterItem, OcrRequest, OcrResponse, SubmitReadingRequest
from app.services.meter_service import submit_reading
from app.services.ocr_client import OcrClient

router = APIRouter(prefix="/meters", tags=["meters"])
ocr_client = OcrClient()


@router.get("", response_model=MetersResponse)
def list_meters(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> MetersResponse:
    rows = db.scalars(select(Meter).where(Meter.user_id == current_user.id)).all()
    return MetersResponse(
        data=[
            MeterItem(
                id=str(m.id),
                meter_type=m.meter_type,
                serial_number=m.serial_number,
                last_reading=m.last_reading,
                days_until_due=m.days_until_due,
                is_overdue=m.is_overdue,
            )
            for m in rows
        ]
    )


@router.post("/ocr", response_model=OcrResponse)
async def meter_ocr(payload: OcrRequest, _: User = Depends(get_current_user)) -> OcrResponse:
    try:
        image_size = len(base64.b64decode(payload.imageBase64, validate=False))
    except Exception:
        raise validation_error("Invalid imageBase64 payload")
    if image_size > settings.max_ocr_image_bytes:
        raise validation_error("Image exceeds max allowed size")

    result = await ocr_client.parse_meter(payload.fileName, payload.imageBase64)
    return OcrResponse(data=result)


@router.post("/readings")
def create_reading(
    payload: SubmitReadingRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    row = submit_reading(
        db,
        actor=current_user,
        meter_id=payload.meter_id,
        reading=payload.reading,
        source=payload.source,
        ocr_confidence=payload.ocr_confidence,
    )
    return {"data": {"id": str(row.id)}}
