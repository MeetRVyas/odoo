from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles

from .dependencies import templates 
from .database import engine
from . import models
from .routers import auth, users, expenses

models.Base.metadata.create_all(bind=engine)

app = FastAPI()

app.mount("/static", StaticFiles(directory="static"), name="static")

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(expenses.router)