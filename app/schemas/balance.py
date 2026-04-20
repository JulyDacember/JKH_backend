from decimal import Decimal

from pydantic import BaseModel


class BalanceData(BaseModel):
    current_amount: Decimal


class BalanceResponse(BaseModel):
    data: BalanceData
