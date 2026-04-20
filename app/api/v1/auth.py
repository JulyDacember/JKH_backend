from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.errors import unauthorized
from app.db.session import get_db
from app.schemas.auth import LoginData, LoginRequest, LoginResponse
from app.services.auth_service import login

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=LoginResponse)
def login_user(payload: LoginRequest, db: Session = Depends(get_db)) -> LoginResponse:
    token = login(db, payload.email, payload.password)
    if not token:
        raise unauthorized()
    return LoginResponse(data=LoginData(access_token=token))
