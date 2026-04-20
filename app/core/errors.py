from fastapi import HTTPException, status


def api_error(code: str, message: str, status_code: int) -> HTTPException:
    return HTTPException(status_code=status_code, detail={"error": {"code": code, "message": message}})


def unauthorized() -> HTTPException:
    return api_error("UNAUTHORIZED", "Unauthorized", status.HTTP_401_UNAUTHORIZED)


def forbidden() -> HTTPException:
    return api_error("FORBIDDEN", "Forbidden", status.HTTP_403_FORBIDDEN)


def not_found(message: str = "Resource not found") -> HTTPException:
    return api_error("NOT_FOUND", message, status.HTTP_404_NOT_FOUND)


def validation_error(message: str = "Validation error") -> HTTPException:
    return api_error("VALIDATION_ERROR", message, status.HTTP_422_UNPROCESSABLE_ENTITY)


def ocr_timeout() -> HTTPException:
    return api_error("OCR_TIMEOUT", "OCR service timeout", status.HTTP_504_GATEWAY_TIMEOUT)


def ocr_unavailable() -> HTTPException:
    return api_error("OCR_UNAVAILABLE", "OCR service unavailable", status.HTTP_503_SERVICE_UNAVAILABLE)
