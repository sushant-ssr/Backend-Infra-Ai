from pydantic import BaseModel, EmailStr, ConfigDict, Field
from datetime import datetime
from typing import Optional
from typing import Annotated

class Task_content(BaseModel):
    id : int
    title: str
    content: str
    completed:bool # by default false even if don't provide anything it pretends to incomplete

class UserCreate(BaseModel):
    email: EmailStr
    password:str


class UserOut(BaseModel):
    id: int
    email: EmailStr
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)  # You’ll notice you rarely see it in your UserCreate or TaskCreate classes. Here is the logic:
                            #UserCreate: Data comes from the User (Postman) as JSON (a dictionary). Pydantic knows how to read that naturally. No config needed.
                            #UserOut / Response_task: Data comes from the Database as a complex SQLAlchemy object. Pydantic needs help reading it. Config is required.


class Response_task(Task_content):
    created_at: datetime 
    owner_id: int
    owner: UserOut
    # looks similar to Task_content but in postman we saw Task_content provided only title, content, completed but if time to which is not important for the users, Use respose task
    model_config = ConfigDict(from_attributes=True)
        # Objects vs. Dictionaries: SQLAlchemy returns Objects (where you access data like task.title). Pydantic usually expects Dictionaries (like task["title"]). This setting tells Pydantic: "It’s okay to read data using dots (attributes) instead of brackets.",  Pydantic expect dictionary but database objects are not in dictionary so this line is needed

class TaskOut(BaseModel): # Use BaseModel here, not Task_content Do not inherit from Task_content here, because the data coming from your query isn't a "Task with extra fields"—it is a Dictionary containing a Task and a Count.
    Task: Response_task
    votes: int

    model_config = ConfigDict(from_attributes=True)  # Mandatory for SQLAlchemy compatibility


class UserLogin(BaseModel): # this is not needed if you are using OAuth2PasswordRequestForm
    email: EmailStr
    password: str


# for verification of if user logged in or if valid or not still
class Token(BaseModel):
    access_token:str
    token_type:str

class TokenData(BaseModel): # the data we embedded into  access token like id, expire time.
    id: Optional[str]=None


# schema for voting
class Vote(BaseModel):
    task_id:int
    dir:Annotated[int, Field(ge=0, le=1)] # for the 1 means to like 0 means to remove like the task

