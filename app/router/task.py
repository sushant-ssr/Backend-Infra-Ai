# done using sqlalchemy
from fastapi import FastAPI, status, HTTPException, Depends, APIRouter

from .. import model
from .. import oauth2
from ..database import engine, get_db
from sqlalchemy.orm import Session
from sqlalchemy import func # access to function like count() in database
from ..schema import Task_content, Response_task, TaskOut
from typing import List, Optional


# model.Base.metadata.create_all(bind=engine) # this creates actual physical table in the database

router=APIRouter(
    prefix="/tasks",
    tags=['To-Tasks']
)

# remember: Depend() is use  for “Before running this function, run something else and give me the result.” so it is written in parameter to make something ready already before running function


@router.get("/", response_model=List[TaskOut]) #  you are returning a list of tasks from the database, but your response_model is likely defined as a single task schema. So, List[] is used here
def get_tasks(db: Session = Depends(get_db), current_user: model.User = Depends(oauth2.get_current_user), skip: int = 0, limit: int = 10, search: Optional[str]=""): #anytime we perform the operation with sqlalchemy we have to pass the parameter of SESSION 
    # {{URL}}tasks?limit=2&skip=1&search=Watch%20movie:- some url for example
    # i used this as url in postman:- {{URL}}tasks?limit=2&skip=1
    results= db.query(model.Task, func.count(model.Votes.task_id).label("votes")).join(model.Votes, model.Votes.task_id==model.Task.id, isouter=True).group_by(model.Task.id).filter( model.Task.owner_id== current_user.id, model.Task.title.contains(search)).limit(limit).offset(skip).all() # for outer left join as by default the data of join is in the inner left join # label helps for naming the count as vote
    return results

"""
Flow
a) get_db()
Creates DB session
b) get_current_user()

Internally:

Extract token
Verify JWT
Get user_id

Query DB:

user = db.query(User).filter(User.id == token_data.id).first()
Return full User object
"""


@router.get("/latest", response_model=TaskOut) # even this was correct i had to move above get("/tasks/{id}") as the path parameter looks similar to "/task/{id}" so "latest" would be considered as id in str so throws 422 error, So path order matters here,  we have to be careful when we accidentally route another path
def get_latest_task(db: Session= Depends(get_db), current_user: model.User = Depends(oauth2.get_current_user)):
    tasks=db.query(model.Task, func.count(model.Votes.task_id).label("votes")).join(model.Votes, model.Votes.task_id==model.Task.id, isouter=True).group_by(model.Task.id).filter(model.Task.owner_id== current_user.id).order_by(model.Task.id.desc()).first()
    return tasks

# retreiving through the id
@router.get("/{id}", response_model=TaskOut)
def get_tasks_by_id(id:int, db: Session= Depends(get_db),  current_user: model.User = Depends(oauth2.get_current_user)): 
    task=db.query(model.Task, func.count(model.Votes.task_id).label("votes")).join(model.Votes, model.Votes.task_id==model.Task.id, isouter=True).group_by(model.Task.id).filter(model.Task.id==id).first() # this works for the primary key only
    # task=db.query(model.Task).filter(model.Task.id==id).all() # this works for filtering like using WHERE
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail= f"Task with id {id} was not found")
    return task



#FastAPI takes your SQLAlchemy object, converts it into JSON, and sends it back to the user. Because of the refresh, the user will see the id assigned by the database.
@router.post("/", status_code=status.HTTP_201_CREATED, response_model=Response_task)
def create_tasks(new_task:Task_content, db: Session= Depends(get_db), current_user: model.User = Depends(oauth2.get_current_user)): # By adding Depends(oauth2.get_current_user), you are telling FastAPI: "Nobody can create a task unless they are logged in." Your create_tasks code never even runs for unauthenticated users. It keeps your database clean from spam. now this create_tasks is now dependency to get_current_user. this forces users to have to be logged in before they actually create task
    
    # task=model.Task(title=new_task.title, content= new_task.content, completed=new_task.completed) # this way can be inefficient if there will be many more columns so what we can do is we can unpack the new_task.dict() or new_task.model_dump() dicctionary. 1st thing must is to convert new_task to dictionary
    task=model.Task(owner_id=current_user.id, **new_task.model_dump()) # ** takes all the keys and values from your dictionary and "unpacks" them into the exact format the database model needs. # 2. Unpack it into another function or model like another_task = TaskModel(**task_dict)
# This is exactly the same as:
# another_task = TaskModel(title="Buy milk", priority=1)
    db.add(task) # add the data
    db.commit()   # make changes
    db.refresh(task) # 	Python gets the latest DB values. refresh() is like a Sync ( the process of ensuring that the data on two or more devices is consistent and up to date) Button. It tells Python: "Go back to the database, look at the row for this task, and update my local Python variable with any new info you find
    return task



@router.delete("/{id}")
def delete_tasks(id:int, db: Session= Depends(get_db), current_user: model.User = Depends(oauth2.get_current_user)):
    task_query= db.query(model.Task).filter(model.Task.id==id)
    task: model.Task | None =task_query.first() # its like either model.task or None
    # Run the query and give me the first result if it exists, otherwise give me None
    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    
    if bool(task.owner_id != current_user.id): # had to add  bool() as the logic is right but still showing error, so i force Pylance to stop analyzing the SQLAlchemy logic and just look at the result.
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not Authorized to perform  requested action")

    task_query.delete(synchronize_session='fetch') # Use synchronize_session=False to make your API a tiny bit faster when you don't care about the Python object anymore. # synchronize_session='fetch' (The default/safe way): SQLAlchemy has to look through all the objects in your "Notebook" and find which ones were just deleted to cross them out.
    db.commit()
    return {"message": "Successfully deleted"} 


@router.put("/{id}")
def update_tasks(update_task:Task_content, id: int, db:Session= Depends(get_db), current_user: model.User = Depends(oauth2.get_current_user)): 
    task_query=db.query(model.Task).filter(model.Task.id ==id)
    task=task_query.first()
    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    if bool(task.owner_id != current_user.id):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not Authorized to perform  requested action")
    task_query.update(update_task.model_dump(), synchronize_session=False)  # type:ignore
    #  SQLAlchemy’s update() method accepts a dictionary where the keys match your database column names.
    # update ( except deictioany directly so  ** required)
    db.commit()
    db.refresh(task) # if any proper change of adding or modifying to see change write refresh()
    return task


# sychronize_session= False, 'evalute', 'fetch'::= When you run a bulk delete, SQLAlchemy sends a command directly to the database. However, your Python program might still have objects in its memory that "think" they still exist. This parameter tells SQLAlchemy how to handle those stale objects

# Your get_current_user function doesn't just return a number; it goes to the database and pulls out the entire folder (object) for that user. So, your label must match what's actually inside the box.
""""
Summary: as at 1st based on tutorial i had current_user_id:int but now i changed it to current_user_id : model.User
int = Just a number (cannot have a .id attribute).
model.User = A complete profile (has .id, .email, etc.)
"""