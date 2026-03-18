# this is considered as not managed code for the path operation so we make the router with these codes into task.py and user.py
# done using sqlalchemy
from fastapi import FastAPI, status, HTTPException, Depends
from . import model
from .database import engine, get_db
from sqlalchemy.orm import Session
from .schema import Task_content, Response_task, UserCreate, UserOut
from typing import List
from .utils import hash
from .router import task,user, auth
model.Base.metadata.create_all(bind=engine) # this creates actual physical table in the database

app=FastAPI()
    
# this router is created the every code written here is managed to another folder and this router routes the road to that file and runs programs, this made codes looks minimal and more managed than before
app.include_router(task.router)
app.include_router(user.router)
app.include_router(auth.router)


