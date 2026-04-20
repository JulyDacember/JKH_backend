import base64
from decimal import Decimal, InvalidOperation

import httpx

from app.core.config import settings
from app.core.errors import ocr_timeout, ocr_unavailable, validation_error
from app.schemas.meter import OcrData


class OcrClient:
    async def parse_meter(self, file_name: str, image_base64: str) -> OcrData:
        try:
            image_bytes = base64.b64decode(image_base64, validate=False)
        except Exception:
            raise validation_error("Invalid imageBase64 payload")

        timeout = httpx.Timeout(settings.ocr_timeout_seconds)
        last_exc: Exception | None = None

        for _ in range(settings.ocr_retries + 1):
            try:
                async with httpx.AsyncClient(base_url=settings.ocr_base_url, timeout=timeout) as client:
                    files = {"file": (file_name, image_bytes, "image/jpeg")}
                    response = await client.post("/recognize", files=files)
                    response.raise_for_status()
                    body = response.json()
                    return self._normalize(body)
            except httpx.TimeoutException as exc:
                last_exc = exc
            except httpx.HTTPError as exc:
                last_exc = exc

        if isinstance(last_exc, httpx.TimeoutException):
            raise ocr_timeout()
        raise ocr_unavailable()

    @staticmethod
    def _normalize(body: dict) -> OcrData:
        if body.get("status") == "error":
            message = str(body.get("message") or "OCR failed to recognize meter value")
            raise validation_error(message)

        data = body.get("data", body)
        raw_reading = str(data.get("reading") or data.get("text") or "").strip()
        raw_conf = data.get("confidence", data.get("conf", 0))

        try:
            Decimal(raw_reading)
        except (InvalidOperation, TypeError):
            raise validation_error("OCR returned invalid reading")

        try:
            if isinstance(raw_conf, str) and raw_conf.endswith("%"):
                confidence = float(raw_conf.strip().rstrip("%")) / 100.0
            else:
                confidence = float(raw_conf)
        except (TypeError, ValueError):
            confidence = 0.0

        confidence = max(0.0, min(1.0, confidence))
        return OcrData(reading=raw_reading, confidence=confidence)
