from fastapi import APIRouter, Depends, Form, Request, HTTPException
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from datetime import datetime

from .. import crud, models, schemas, security
from ..database import get_db

router = APIRouter(prefix="/expenses", tags=["expenses"])

@router.post("/create", response_class=RedirectResponse)
def create_expense_from_form(
    request: Request,
    db: Session = Depends(get_db),
    amount: float = Form(...),
    currency: str = Form(...),
    category: str = Form(...),
    expense_date: datetime = Form(...),
    description: str = Form(None)
):
    current_user = security.login_required(request, db)
    if isinstance(current_user, RedirectResponse):
        return current_user

    expense_schema = schemas.ExpenseCreate(
        amount=amount, currency=currency, category=category,
        expense_date=expense_date, description=description
    )
    crud.create_expense(db=db, expense=expense_schema, owner_id=current_user.id, company_id=current_user.company_id)
    return RedirectResponse(url="/dashboard", status_code=303)

@router.post("/{expense_id}/approve", response_class=RedirectResponse)
def approve_expense(expense_id: int, request: Request, db: Session = Depends(get_db)):
    current_user = security.login_required(request, db)
    if isinstance(current_user, RedirectResponse):
        return current_user

    expense = crud.get_expense_by_id(db, expense_id=expense_id)
    if not expense or expense.owner.manager_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to approve this expense")

    crud.update_expense_status(db, expense_id=expense_id, status=models.ExpenseStatusEnum.Approved)
    return RedirectResponse(url="/dashboard", status_code=303)

@router.post("/{expense_id}/reject", response_class=RedirectResponse)
def reject_expense(expense_id: int, request: Request, db: Session = Depends(get_db)):
    current_user = security.login_required(request, db)
    if isinstance(current_user, RedirectResponse):
        return current_user
    
    expense = crud.get_expense_by_id(db, expense_id=expense_id)
    if not expense or expense.owner.manager_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to reject this expense")
        
    crud.update_expense_status(db, expense_id=expense_id, status=models.ExpenseStatusEnum.Rejected)
    return RedirectResponse(url="/dashboard", status_code=303)