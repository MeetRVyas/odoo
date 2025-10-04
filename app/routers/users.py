from fastapi import APIRouter, Depends, Form, Request, HTTPException
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from typing import Optional

from .. import crud, models, schemas, security  # Added 'schemas' to this import
from ..database import get_db

router = APIRouter(prefix="/users", tags=["users"])

@router.post("/create", response_class=RedirectResponse)
def create_user_from_form(
    request: Request,
    db: Session = Depends(get_db),
    name: str = Form(...),
    email: str = Form(...),
    password: str = Form(...),
    role: models.RoleEnum = Form(...),
    manager_id: Optional[str] = Form(None)  # Receive as string to handle ""
):
    current_user = security.login_required(request, db)
    # Check if login_required returned a redirect, or if the user is not an admin
    if isinstance(current_user, RedirectResponse) or current_user.role != models.RoleEnum.Admin:
         # Redirect with an error message in the query parameter
         return RedirectResponse(url="/dashboard?error=Unauthorized", status_code=303)

    # Convert empty string from form to None for the database
    final_manager_id = int(manager_id) if manager_id else None
        
    db_user = crud.get_user_by_email(db, email=email)
    if db_user:
        return RedirectResponse(url="/dashboard?error=Email+already+registered", status_code=303)

    user_schema = schemas.UserCreate(
        name=name, email=email, password=password, role=role, manager_id=final_manager_id
    )
    crud.create_user(db=db, user=user_schema, company_id=current_user.company_id)
    return RedirectResponse(url="/dashboard?message=User+created+successfully", status_code=303)

@router.post("/{user_id}/delete", response_class=RedirectResponse)
def delete_user(user_id: int, request: Request, db: Session = Depends(get_db)):
    current_user = security.login_required(request, db)
    if isinstance(current_user, RedirectResponse) or current_user.role != models.RoleEnum.Admin:
         return RedirectResponse(url="/dashboard?error=Unauthorized", status_code=303)
    
    # Prevent an admin from deleting themselves
    if current_user.id == user_id:
        return RedirectResponse(url="/dashboard?error=Cannot+delete+yourself", status_code=303)

    crud.delete_user_by_id(db, user_id=user_id)
    return RedirectResponse(url="/dashboard?message=User+deleted", status_code=303)