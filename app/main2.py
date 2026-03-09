# done using sqlalchemy
from fastapi import FastAPI, status, HTTPException, Depends
from . import model
from .database import engine, get_db
from sqlalchemy.orm import Session
from .schema import Task_content, Response_task, UserCreate, UserOut
from typing import List
from passlib.context import CryptContext

pwd_context=CryptContext(schemes=["argon2"], deprecated='auto')
# schemes=["bcrypt"]:  tells the context to use the bcrypt algorithm as the primary method for hashing.
# deprecated='auto': This allows the system to identify old password hashes when a user logs in, so you can automatically re-hash them using the new, better algorithm without the user noticing.
model.Base.metadata.create_all(bind=engine) # this creates actual physical table in the database

app=FastAPI()
    


@app.get("/tasks", response_model=List[Response_task]) #  you are returning a list of tasks from the database, but your response_model is likely defined as a single task schema. So, List[] is used here
def test_tasks(db: Session = Depends(get_db)): #anytime we perform the operation with sqlalchemy we have to pass the parameter of SESSION 
    tasks=db.query(model.Task).all()
    return tasks



@app.get("/tasks/latest", response_model=Response_task) # even this was correct i had to move above get("/tasks/{id}") as the path parameter looks similar to "/task/{id}" so "latest" would be considered as id in str so throws 422 error, So path order matters here,  we have to be careful when we accidentally route another path
def get_latest_task(db: Session= Depends(get_db)):
    tasks=db.query(model.Task).order_by(model.Task.id.desc()).first()
    return tasks

# retreiving through the id
@app.get("/tasks/{id}", response_model=Response_task)
def get_tasks_by_id(id:int, db: Session= Depends(get_db)): 
    task=db.query(model.Task).get(id) # this works for the primary key only
    # task=db.query(model.Task).filter(model.Task.id==id).all() # this works for filtering like using WHERE
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail= f"Task with id {id} was not found")
    return task



#FastAPI takes your SQLAlchemy object, converts it into JSON, and sends it back to the user. Because of the refresh, the user will see the id assigned by the database.
@app.post("/tasks", status_code=status.HTTP_201_CREATED, response_model=Response_task)
def create_tasks(new_task:Task_content, db: Session= Depends(get_db)):
    # task=model.Task(title=new_task.title, content= new_task.content, completed=new_task.completed) # this way can be inefficient if there will be many more columns so what we can do is we can unpack the new_task.dict() or new_task.model_dump() dicctionary. 1st thing must is to convert new_task to dictionary
    task=model.Task(**new_task.model_dump())
    db.add(task) # add the data
    db.commit()   # make changes
    db.refresh(task) # 	Python gets the latest DB values. refresh() is like a Sync Button. It tells Python: "Go back to the database, look at the row for this task, and update my local Python variable with any new info you find
    return task



@app.delete("/tasks/{id}")
def delete_tasks(id:int, db: Session= Depends(get_db)):
    task= db.query(model.Task).filter(model.Task.id==id)
    if task.first() is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    task.delete(synchronize_session='fetch') # Use synchronize_session=False to make your API a tiny bit faster when you don't care about the Python object anymore. # synchronize_session='fetch' (The default/safe way): SQLAlchemy has to look through all the objects in your "Notebook" and find which ones were just deleted to cross them out.
    db.commit()
    return {"message": "Successfully deleted"} 


@app.put("/tasks/{id}")
def update_tasks(update_task:Task_content, id: int, db:Session= Depends(get_db)): 
    task_query=db.query(model.Task).filter(model.Task.id ==id)
    task=task_query.first()
    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    task_query.update(update_task.model_dump(), synchronize_session=False)  # type:ignore
    db.commit()
    db.refresh(task) # if any proper change of adding or modifying to see change write refresh()
    return task


# sychronize_session= False, 'evalute', 'fetch'::= When you run a bulk delete, SQLAlchemy sends a command directly to the database. However, your Python program might still have objects in its memory that "think" they still exist. This parameter tells SQLAlchemy how to handle those stale objects



@app.post("/users", status_code=status.HTTP_201_CREATED, response_model=UserOut)
def create_users(new_user:UserCreate,db: Session= Depends(get_db)):
    # hash the password
    hashed_password=pwd_context.hash(new_user.password) 
    new_user.password=hashed_password
    
    new_user= model.User(**new_user.model_dump())
    try:
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
    except:
        db.rollback()
        raise HTTPException(status_code=400, detail="User already exists")
    return new_user