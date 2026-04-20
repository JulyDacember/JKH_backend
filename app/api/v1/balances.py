from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.models import Balance, User
from app.db.session import get_db
from app.schemas.balance import BalanceData, BalanceResponse

router = APIRouter(prefix="/balances", tags=["balances"])


@router.get("/current", response_model=BalanceResponse)
def current_balance(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> BalanceResponse:
    row = db.scalar(select(Balance).where(Balance.user_id == current_user.id))
    amount = row.current_amount if row else 0
    return BalanceResponse(data=BalanceData(current_amount=amount))
