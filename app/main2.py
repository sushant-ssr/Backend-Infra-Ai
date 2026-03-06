# done using raw sql i.e using pyscopg2
from fastapi import FastAPI, Response, status, HTTPException, Depends
from typing import Optional
from pydantic import BaseModel
from random import randrange
import psycopg2 as ps # uses psycopg2 as the "driver" to send commands to PostgreSQL.
from psycopg2.extras import RealDictCursor 
import time
from . import model
from .database import engine, get_db
from sqlalchemy.orm import Session

model.Base.metadata.create_all(bind=engine) # this creates actual physical table in the database



app=FastAPI()

class Post(BaseModel):
    title: str
    content: str
    completed:bool=False # by default true even if don't provide anything it pretends to complete
    
class Update(Post):
    pass

while True: # tries to connect  to database continuosly
    try:
        conn=ps.connect(host='localhost', database='fastapi', user='postgres', password='sushant', cursor_factory=RealDictCursor) # RealDictCursor:By default, psycopg2 returns data as tuples (a list of values). When you use RealDictCursor, it returns data as Python dictionaries making easy for fastapi JSON 
        cursor=conn.cursor()
        print("Database connection was successful!")
        break

    except Exception as error:
        print(f"Connecting to database failed due to {error}")
        time.sleep(2) # added timer for 2 seconds to wait for 2 seconds before trying to reconnect while in loop 
    

@app.get("/tasks")
def test_tasks(db: Session = Depends(get_db)): #anytime we perform the operation with sqlalchemy we have to pass the parameter of SESSION 
    tasks=db.query(model.Task).all()
    return {"data":tasks}




@app.get("/tasks/latest") # even this was correct i had to move above get("/tasks/{id}") as the path parameter looks similar to "/task/{id}" so "latest" would be considered as id in str so throws 422 error, So path order matters here,  we have to be careful when we accidentally route another path
def get_latest_task(db: Session= Depends(get_db)):
    tasks=db.query(model.Task).order_by(model.Task.id.desc()).first()
    return {"latest_task": tasks}

# retreiving through the id
@app.get("/tasks/{id}")
def get_tasks_by_id(id:int, db: Session= Depends(get_db)): 
    task=db.query(model.Task).get(id) # this works for the primary key only
    # task=db.query(model.Task).filter(model.Task.id==id).all() # this works for filtering like using WHERE
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail= f"Task with id {id} was not found")
    return {"task":task}



#FastAPI takes your SQLAlchemy object, converts it into JSON, and sends it back to the user. Because of the refresh, the user will see the id assigned by the database.
@app.post("/tasks", status_code=status.HTTP_201_CREATED)
def create_tasks(new_task:Post, db: Session= Depends(get_db)):
    # task=model.Task(title=new_task.title, content= new_task.content, completed=new_task.completed) # this way can be inefficient if there will be many more columns so what we can do is we can unpack the new_task.dict() or new_task.model_dump() dicctionary. 1st thing must is to convert new_task to dictionary
    task=model.Task(**new_task.model_dump())
    db.add(task) # add the data
    db.commit()   # make changes
    db.refresh(task) # 	Python gets the latest DB values. refresh() is like a Sync Button. It tells Python: "Go back to the database, look at the row for this task, and update my local Python variable with any new info you find
    return {"new_task":task}



@app.delete("/tasks/{id}")
def delete_tasks(id:int, db: Session= Depends(get_db)):
    task= db.query(model.Task).filter(model.Task.id==id)
    if task.first() is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    task.delete(synchronize_session='fetch') # Use synchronize_session=False to make your API a tiny bit faster when you don't care about the Python object anymore. # synchronize_session='fetch' (The default/safe way): SQLAlchemy has to look through all the objects in your "Notebook" and find which ones were just deleted to cross them out.
    db.commit()
    return {"message": "Success"} 


@app.put("/tasks/{id}")
def update_tasks(update_task:Update, id: int, db:Session= Depends(get_db)): 
    task_query=db.query(model.Task).filter(model.Task.id ==id)
    task=task_query.first()
    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    task_query.update(update_task.model_dump(), synchronize_session=False)  # type:ignore
    db.commit()
    db.refresh(task)
    return{"update_task":task}



