import asyncio
from fastapi import APIRouter, Depends, HTTPException, status, Request, Form
from fastapi.responses import RedirectResponse, HTMLResponse
from sqlalchemy.orm import Session
from datetime import timedelta
from typing import Optional

from .. import crud, models, schemas, security, services
from ..database import get_db
from ..dependencies import templates

router = APIRouter()

@router.post("/signup", response_class=RedirectResponse)
def signup(
    request: Request,
    db: Session = Depends(get_db),
    company_name: str = Form(...),
    base_currency: str = Form(...),
    admin_name: str = Form(...),
    admin_email: str = Form(...),
    admin_password: str = Form(...)
):
    db_user = crud.get_user_by_email(db, email=admin_email)
    if db_user:
        return templates.TemplateResponse("auth.html", {"request": request, "error": "Email already registered"})
    
    company = crud.create_company(db, company=schemas.CompanyCreate(
        name=company_name, base_currency=base_currency
    ))
    
    admin_user_schema = schemas.UserCreate(
        name=admin_name,
        email=admin_email,
        password=admin_password,
        role=models.RoleEnum.Admin
    )
    crud.create_user(db, user=admin_user_schema, company_id=company.id)
    
    return RedirectResponse(url="/?message=Signup+successful.+Please+login.", status_code=status.HTTP_303_SEE_OTHER)


@router.post("/token", response_class=RedirectResponse)
async def login_for_access_token(
    request: Request,
    db: Session = Depends(get_db),
    username: str = Form(...),
    password: str = Form(...)
):
    user = crud.get_user_by_email(db, email=username)
    if not user or not security.verify_password(password, user.hashed_password):
        return templates.TemplateResponse("auth.html", {"request": request, "error": "Incorrect email or password"})
    
    access_token_expires = timedelta(minutes=security.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = security.create_access_token(
        data={"sub": user.email}, expires_delta=access_token_expires
    )
    
    response = RedirectResponse(url="/dashboard", status_code=status.HTTP_303_SEE_OTHER)
    response.set_cookie(key="access_token", value=access_token, httponly=True)
    return response

@router.post("/logout", response_class=RedirectResponse)
async def logout():
    response = RedirectResponse(url="/", status_code=status.HTTP_303_SEE_OTHER)
    response.delete_cookie(key="access_token")
    return response

@router.get("/dashboard", response_class=HTMLResponse)
async def dashboard(request: Request, db: Session = Depends(get_db), status_filter: Optional[str] = None):
    current_user = security.login_required(request, db)
    if isinstance(current_user, RedirectResponse):
        return current_user

    message = request.query_params.get('message')
    error = request.query_params.get('error')

    context = {"request": request, "current_user": current_user, "message": message, "error": error}
    
    my_expenses_query = db.query(models.Expense).filter(models.Expense.owner_id == current_user.id)
    if status_filter and status_filter in ["Pending", "Approved", "Rejected"]:
        my_expenses_query = my_expenses_query.filter(models.Expense.status == status_filter)
    context["my_expenses"] = my_expenses_query.order_by(models.Expense.expense_date.desc()).all()

    if current_user.role in [models.RoleEnum.Manager, models.RoleEnum.Admin]:
        team_expenses_raw = crud.get_expenses_for_manager(db, manager_id=current_user.id)
        
        # Create conversion tasks to run concurrently
        conversion_tasks = []
        for expense in team_expenses_raw:
            task = services.convert_currency(
                expense.amount,
                expense.currency,
                current_user.company.base_currency
            )
            conversion_tasks.append(task)
        
        # Run all currency conversion tasks
        converted_amounts = await asyncio.gather(*conversion_tasks)

        # Combine the original expense with its converted amount
        team_expenses_converted = []
        for i, expense in enumerate(team_expenses_raw):
            team_expenses_converted.append({
                "expense": expense,
                "converted_amount": converted_amounts[i]
            })
        context["team_expenses"] = team_expenses_converted

    if current_user.role == models.RoleEnum.Admin:
        all_users = crud.get_users_by_company(db, company_id=current_user.company_id)
        context["all_users"] = all_users

    return templates.TemplateResponse("dashboard.html", context)

# Add this route to the bottom of auth.py
@router.get("/", response_class=HTMLResponse)
def read_root(request: Request):
    message = request.query_params.get('message')
    return templates.TemplateResponse("auth.html", {"request": request, "message": message})