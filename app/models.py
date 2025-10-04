import enum
from sqlalchemy import (Boolean, Column, Integer, String, DateTime, Float,
                        ForeignKey, Enum as SQLAlchemyEnum)
from sqlalchemy.orm import relationship
from .database import Base

class RoleEnum(str, enum.Enum):
    Admin = "Admin"
    Manager = "Manager"
    Employee = "Employee"

class ExpenseStatusEnum(str, enum.Enum):
    Pending = "Pending"
    Approved = "Approved"
    Rejected = "Rejected"

class Company(Base):
    __tablename__ = "companies"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True, nullable=False)
    base_currency = Column(String, nullable=False)

    users = relationship("User", back_populates="company")
    expenses = relationship("Expense", back_populates="company")

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    role = Column(SQLAlchemyEnum(RoleEnum), nullable=False)
    
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=False)
    manager_id = Column(Integer, ForeignKey("users.id"), nullable=True)

    company = relationship("Company", back_populates="users")
    manager = relationship("User", remote_side=[id], backref="employees")
    expenses = relationship("Expense", back_populates="owner")

class Expense(Base):
    __tablename__ = "expenses"

    id = Column(Integer, primary_key=True, index=True)
    amount = Column(Float, nullable=False)
    currency = Column(String(3), nullable=False) # e.g., 'USD', 'INR'
    category = Column(String, nullable=False)
    description = Column(String)
    expense_date = Column(DateTime, nullable=False)
    status = Column(SQLAlchemyEnum(ExpenseStatusEnum), default=ExpenseStatusEnum.Pending, nullable=False)
    receipt_url = Column(String, nullable=True)

    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=False)

    owner = relationship("User", back_populates="expenses")
    company = relationship("Company", back_populates="expenses")