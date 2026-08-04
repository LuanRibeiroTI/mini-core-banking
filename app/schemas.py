from typing import List
from pydantic import BaseModel


class AccountCreate(BaseModel):
    cpf: str
    name: str
    balance: float = 0.0


class AccountResponse(AccountCreate):
    id: int

    class Config:
        from_attributes = True


class TransactionCreate(BaseModel):
    source_account_id: int
    target_account_id: int
    amount: float


class TransactionResponse(TransactionCreate):
    id: int

    class Config:
        from_attributes = True


class StatementResponse(BaseModel):
    account_id: int
    current_balance: float
    transactions: List[TransactionResponse]