from decimal import Decimal

from pydantic import BaseModel, Field


class MeterItem(BaseModel):
    id: str
    meter_type: str
    serial_number: str
    last_reading: Decimal
    days_until_due: int
    is_overdue: bool


class MetersResponse(BaseModel):
    data: list[MeterItem]


class OcrRequest(BaseModel):
    fileName: str
    imageBase64: str


class OcrData(BaseModel):
    reading: str
    confidence: float = Field(ge=0.0, le=1.0)


class OcrResponse(BaseModel):
    data: OcrData


class SubmitReadingRequest(BaseModel):
    meter_id: str
    reading: Decimal = Field(gt=0)
    source: str = "manual"
    ocr_confidence: float | None = Field(default=None, ge=0.0, le=1.0)
