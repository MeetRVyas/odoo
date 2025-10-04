from sqlalchemy.orm import Session
from . import models, schemas, security

def get_user(db: Session, user_id: int):
    return db.query(models.User).filter(models.User.id == user_id).first()

def get_user_by_email(db: Session, email: str):
    return db.query(models.User).filter(models.User.email == email).first()

def get_users_by_company(db: Session, company_id: int, skip: int = 0, limit: int = 100):
    return db.query(models.User).filter(models.User.company_id == company_id).offset(skip).limit(limit).all()

def create_user(db: Session, user: schemas.UserCreate, company_id: int):
    hashed_password = security.get_password_hash(user.password)
    db_user = models.User(
        email=user.email,
        name=user.name,
        hashed_password=hashed_password,
        role=user.role,
        company_id=company_id,
        manager_id=user.manager_id
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def update_user(db: Session, user_id: int, user_update: schemas.UserUpdate):
    db_user = get_user(db, user_id)
    if not db_user:
        return None
    
    update_data = user_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_user, key, value)
        
    db.commit()
    db.refresh(db_user)
    return db_user

def create_company(db: Session, company: schemas.CompanyCreate):
    db_company = models.Company(name=company.name, base_currency=company.base_currency)
    db.add(db_company)
    db.commit()
    db.refresh(db_company)
    return db_company

def get_company(db: Session, company_id: int):
    return db.query(models.Company).filter(models.Company.id == company_id).first()

def create_expense(db: Session, expense: schemas.ExpenseCreate, owner_id: int, company_id: int):
    db_expense = models.Expense(
        **expense.model_dump(),
        owner_id=owner_id,
        company_id=company_id
    )
    db.add(db_expense)
    db.commit()
    db.refresh(db_expense)
    return db_expense

def get_expenses_by_user(db: Session, user_id: int, skip: int = 0, limit: int = 100):
    return db.query(models.Expense).filter(models.Expense.owner_id == user_id).offset(skip).limit(limit).all()

def get_expense_by_id(db: Session, expense_id: int):
    return db.query(models.Expense).filter(models.Expense.id == expense_id).first()

def update_expense_status(db: Session, expense_id: int, status: models.ExpenseStatusEnum):
    db_expense = get_expense_by_id(db, expense_id)
    if db_expense:
        db_expense.status = status
        db.commit()
        db.refresh(db_expense)
    return db_expense

def get_expenses_for_manager(db: Session, manager_id: int, skip: int = 0, limit: int = 100):
    return db.query(models.Expense).join(models.User, models.Expense.owner_id == models.User.id)\
        .filter(models.User.manager_id == manager_id)\
        .order_by(models.Expense.expense_date.desc())\
        .offset(skip).limit(limit).all()

def delete_user_by_id(db: Session, user_id: int):
    db_user = db.query(models.User).filter(models.User.id == user_id).first()
    if db_user:
        # First, nullify manager_id for any user managed by this user
        db.query(models.User).filter(models.User.manager_id == user_id).update({"manager_id": None})
        # Note: A more robust system would re-assign expenses, but for now we'll just delete the user
        db.delete(db_user)
        db.commit()
        return True
    return False