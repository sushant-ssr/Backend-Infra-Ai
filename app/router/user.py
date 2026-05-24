# done using sqlalchemy
from fastapi import FastAPI, status, HTTPException, Depends, APIRouter
from .. import model
from ..database import engine, get_db
from sqlalchemy.orm import Session
from ..schema import  UserCreate, UserOut
from typing import List
from ..utils import hash_password

# model.Base.metadata.create_all(bind=engine) # this creates actual physical table in the database

router=APIRouter(
    prefix="/users",
    tags=['Users']
)

@router.post("/", status_code=status.HTTP_201_CREATED, response_model=UserOut)
def create_users(new_user:UserCreate,db: Session= Depends(get_db)):
    # hash the password
    hashed_password= hash_password(new_user.password)
    new_user.password=hashed_password
    
    new_user= model.User(**new_user.model_dump()) # The database receives the hash, keeping the user's real password safe.
    try:
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
    except:
        db.rollback()
        raise HTTPException(status_code=400, detail="User already exists")
    return new_user

# let's the user see info based on the id
@router.get("/{id}",status_code=status.HTTP_200_OK ,response_model=UserOut)
def get_users(id:int, db: Session= Depends(get_db)):
    user=db.query(model.User).filter(model.User.id==id).first()

    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"User with {id} is not found")
    
    return user