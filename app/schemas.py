from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime
from .models import RoleEnum, ExpenseStatusEnum

class UserBase(BaseModel):
    email: EmailStr
    name: str

class UserCreate(UserBase):
    password: str
    role: RoleEnum
    manager_id: Optional[int] = None

class UserUpdate(BaseModel):
    name: Optional[str] = None
    role: Optional[RoleEnum] = None
    manager_id: Optional[int] = None

class CompanyBase(BaseModel):
    name: str
    base_currency: str

class CompanyCreate(CompanyBase):
    pass

class Company(CompanyBase):
    id: int
    class Config:
        from_attributes = True

class User(UserBase):
    id: int
    role: RoleEnum
    company_id: int
    manager_id: Optional[int] = None
    company: Company

    class Config:
        from_attributes = True

class ExpenseBase(BaseModel):
    amount: float
    currency: str
    category: str
    description: Optional[str] = None
    expense_date: datetime

class ExpenseCreate(ExpenseBase):
    pass

class Expense(ExpenseBase):
    id: int
    status: ExpenseStatusEnum
    owner_id: int
    owner: UserBase

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: Optional[str] = None

class SignupSchema(BaseModel):
    company_name: str
    base_currency: str
    admin_name: str
    admin_email: EmailStr
    admin_password: str