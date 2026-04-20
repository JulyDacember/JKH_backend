from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import String, cast, select
from sqlalchemy.orm import Session

from app.core.errors import forbidden, unauthorized
from app.core.security import decode_token
from app.db.models import User
from app.db.session import get_db

bearer = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
    db: Session = Depends(get_db),
) -> User:
    if not credentials:
        raise unauthorized()

    try:
        payload = decode_token(credentials.credentials)
        user_id = str(payload["sub"])
    except Exception as exc:
        raise unauthorized() from exc

    user = db.scalar(select(User).where(cast(User.id, String) == user_id))
    if not user:
        raise unauthorized()
    return user


def require_admin(current_user: User = Depends(get_current_user)) -> User:
    if current_user.role != "admin":
        raise forbidden()
    return current_user
