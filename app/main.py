from fastapi import FastAPI, Response, status, HTTPException
from typing import Optional
from pydantic import BaseModel
from random import randrange
import psycopg2 as ps # uses psycopg2 as the "driver" to send commands to PostgreSQL.
from psycopg2.extras import RealDictCursor 
import time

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
    

 
my_tasks=[{"title":"Task 1", "content": "Do homework", "id":1},
          {"title":"Task 2", "content": "Play guitar", "id":2},
          {"title":"Task 3", "content": "Draw Pictures", "id":3},
          {"title":"Task 4", "content": "Do projects", "id":4},
          {"title":"Task 5", "content": "Make room clean", "id":5}
          ]

def find_task(id:int):
    for i in my_tasks:
        if i["id"] == id:
            return i
        
def find_index(id:int):
    for index , task in enumerate(my_tasks):
        if task['id']==id:
            return int(index)
    return None # explicitly return None to avoid crashing if any id is missing

        
@app.get("/")
def root():
    return {'message':'Hello world'}

@app.get("/tasks")
def get_tasks():
    cursor.execute("""SELECT * FROM tasks""")
    tasks=cursor.fetchall()
    print(tasks)
    return {"data":tasks}


@app.get("/tasks/latest") # even this was correct i had to move above get("/tasks/{id}") as the path parameter looks similar to "/task/{id}" so "latest" would be considered as id in str so throws 422 error, So path order matters here,  we have to be careful when we accidentally route another path
def get_latest_task():
    cursor.execute("""SELECT * FROM tasks ORDER BY id DESC LIMIT 1""",(id,))
    task=cursor.fetchone()
    return {"latest_task": task}

# retreiving through the id
@app.get("/tasks/{id}")
def get_tasks_by_id(id:int): 
    cursor.execute("""SELECT * FROM tasks WHERE id= %s""", (id,)) # must consider (id,) as tuple when single parameter given
    task=cursor.fetchone()
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail= f"Task with id {id} was not found")
    return {"task":task}




@app.post("/tasks", status_code=status.HTTP_201_CREATED)
def create_tasks(new_task:Post):
    cursor.execute("""INSERT INTO tasks (title, content, completed) VALUES (%s, %s, %s) RETURNING *""", (new_task.title, new_task.content, new_task.completed))
    task=cursor.fetchone()
    conn.commit() # to push the changes to the database with reference to the connection 'conn' to database
    return {"new_task":task}



@app.delete("/tasks/{id}")
def delete_tasks(id:int):
    cursor.execute("""DELETE FROM tasks WHERE id=%s RETURNING *""", (id,))
    deleted_task=cursor.fetchone()
    conn.commit()
    if delete_tasks is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    return {"message": "Success", "deleted_data": deleted_task} 


@app.put("/tasks/{id}")
def update_tasks(update_task:Update, id: int):
    cursor.execute("""UPDATE tasks SET title=%s, content=%s, completed=%s WHERE id=%s RETURNING *""",(update_task.title, update_task.content, update_task.completed,id))
    updated_task=cursor.fetchone()
    conn.commit()  
    if updated_task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    return{"update_task":updated_task}



