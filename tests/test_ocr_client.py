import pytest

from app.core.errors import validation_error
from app.services.ocr_client import OcrClient


def test_ocr_normalization_clamps_confidence() -> None:
    row = OcrClient._normalize({"reading": "123.45", "confidence": 10})
    assert row.reading == "123.45"
    assert row.confidence == 1.0


def test_ocr_normalization_supports_existing_service_format() -> None:
    row = OcrClient._normalize({"status": "success", "data": {"text": "456.7", "conf": "91.00%"}})
    assert row.reading == "456.7"
    assert row.confidence == 0.91


def test_ocr_normalization_invalid_reading() -> None:
    with pytest.raises(Exception) as exc:
        OcrClient._normalize({"reading": "abc", "confidence": 0.8})
    assert exc.value.status_code == validation_error().status_code


def test_ocr_normalization_ocr_business_error_is_validation() -> None:
    with pytest.raises(Exception) as exc:
        OcrClient._normalize({"status": "error", "message": "Digits not found"})
    assert exc.value.status_code == validation_error().status_code
