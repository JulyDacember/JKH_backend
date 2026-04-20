from decimal import Decimal
import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.errors import forbidden, not_found, validation_error
from app.db.models import Activity, Meter, MeterReading, User


def submit_reading(
    db: Session,
    *,
    actor: User,
    meter_id: str,
    reading: Decimal,
    source: str,
    ocr_confidence: float | None,
) -> MeterReading:
    if reading <= 0:
        raise validation_error("Reading must be greater than 0")

    try:
        meter_uuid = uuid.UUID(meter_id)
    except ValueError:
        raise validation_error("Invalid meter_id")

    meter = db.scalar(select(Meter).where(Meter.id == meter_uuid))
    if not meter:
        raise not_found("Meter not found")
    if actor.role != "admin" and meter.user_id != actor.id:
        raise forbidden()

    row = MeterReading(
        meter_id=meter.id,
        user_id=actor.id,
        reading=reading,
        source=source,
        ocr_confidence=ocr_confidence,
    )
    db.add(row)

    meter.last_reading = reading
    meter.days_until_due = 30
    meter.is_overdue = False

    db.add(
        Activity(
            user_id=actor.id,
            type="meter",
            status="success",
            title="Meter reading submitted",
            description=f"New reading submitted for meter {meter.serial_number}",
        )
    )
    db.commit()
    db.refresh(row)
    return row
