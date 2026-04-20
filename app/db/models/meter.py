from datetime import datetime
from decimal import Decimal
import uuid

from sqlalchemy import Boolean, DateTime, Enum, ForeignKey, Numeric, String, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Meter(Base):
    __tablename__ = "meters"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True)
    meter_type: Mapped[str] = mapped_column(
        "type",
        Enum("electricity", "water", "gas", name="meter_type", create_type=False),
        nullable=False,
    )
    serial_number: Mapped[str] = mapped_column("number", String(64), nullable=False)
    last_reading: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
    days_until_due: Mapped[int] = mapped_column(default=0)
    is_overdue: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    owner = relationship("User", back_populates="meters")
    readings = relationship("MeterReading", back_populates="meter")
