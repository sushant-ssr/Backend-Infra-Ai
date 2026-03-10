from pydantic import BaseModel, EmailStr
from datetime import datetime

class Task_content(BaseModel):
    title: str
    content: str
    completed:bool # by default false even if don't provide anything it pretends to incomplete


class Response_task(Task_content):
    created_at: datetime
    pass 
    # looks similar to Task_content but in postman we saw Task_content provided even time and id to which is not important for the users

    class Config:
        from_attributes=True
        # Objects vs. Dictionaries: SQLAlchemy returns Objects (where you access data like task.title). Pydantic usually expects Dictionaries (like task["title"]). This setting tells Pydantic: "It’s okay to read data using dots (attributes) instead of brackets."

class UserCreate(BaseModel):
    email: EmailStr
    password:str


class UserOut(BaseModel):
    id: int
    email: EmailStr
    created_at: datetime

    class Config:
        from_attribute=True


class UserLogin(BaseModel):
    email: EmailStr
    password: str