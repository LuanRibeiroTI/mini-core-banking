from fastapi import Depends, HTTPException, FastAPI
from sqlalchemy.orm import Session

from . import models, schemas
from .database import Base, engine, get_db

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Mini Core Banking")


@app.post("/accounts", response_model=schemas.AccountResponse, status_code=201)
def create_account(account: schemas.AccountCreate, db: Session = Depends(get_db)):
    db_account = (
        db.query(models.Account).filter(models.Account.cpf == account.cpf).first()
    )
    if db_account:
        raise HTTPException(status_code=400, detail="CPF já cadastrado")

    new_account = models.Account(
        cpf=account.cpf, name=account.name, balance=account.balance
    )
    db.add(new_account)
    db.commit()
    db.refresh(new_account)
    return new_account


@app.get("/accounts/{account_id}", response_model=schemas.AccountResponse)
def get_account(account_id: int, db: Session = Depends(get_db)):
    account = (
        db.query(models.Account).filter(models.Account.id == account_id).first()
    )
    if not account:
        raise HTTPException(status_code=404, detail="Conta não encontrada")
    return account


@app.post(
    "/transactions", response_model=schemas.TransactionResponse, status_code=201
)
def create_transaction(
    transaction: schemas.TransactionCreate, db: Session = Depends(get_db)
):
    source_acc = (
        db.query(models.Account)
        .filter(models.Account.id == transaction.source_account_id)
        .first()
    )
    target_acc = (
        db.query(models.Account)
        .filter(models.Account.id == transaction.target_account_id)
        .first()
    )

    if not source_acc:
        raise HTTPException(status_code=404, detail="Conta de origem não encontrada")
    if not target_acc:
        raise HTTPException(status_code=404, detail="Conta de destino não encontrada")
    if source_acc.balance < transaction.amount:
        raise HTTPException(status_code=400, detail="Saldo insuficiente")

    source_acc.balance -= transaction.amount
    target_acc.balance += transaction.amount

    new_tx = models.Transaction(
        source_account_id=transaction.source_account_id,
        target_account_id=transaction.target_account_id,
        amount=transaction.amount,
    )
    db.add(new_tx)
    db.commit()
    db.refresh(new_tx)
    return new_tx


@app.get("/accounts/{account_id}/statement", response_model=schemas.StatementResponse)
def get_statement(account_id: int, db: Session = Depends(get_db)):
    account = (
        db.query(models.Account).filter(models.Account.id == account_id).first()
    )
    if not account:
        raise HTTPException(status_code=404, detail="Conta não encontrada")

    transactions = (
        db.query(models.Transaction)
        .filter(
            (models.Transaction.source_account_id == account_id)
            | (models.Transaction.target_account_id == account_id)
        )
        .all()
    )

    return {
        "account_id": account.id,
        "current_balance": account.balance,
        "transactions": transactions,
    }