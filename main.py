from fastapi import FastAPI
from typing import Optional
from pydantic import BaseModel
from random import randrange
app=FastAPI()

class Post(BaseModel):
    title: str
    content: str
    complete:bool=False # by default true even if don't provide anything it pretends to complete
    satisfaction: Optional[int]= None  # If user don't provide the satisfaction of his work he use something but else if can be none
    # id:int  this is not kept as in post server createted it's id itself
 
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
@app.get("/")
def root():
    return {'message':'Hello world'}

@app.get("/tasks")
def get_tasks():
    return my_tasks

# retreiving through the id
@app.get("/tasks/{id}")
def get_tasks_by_id(id):
    task=find_task(int(id))
    return {"task":task}


@app.post("/tasks")
def create_tasks(new_task:Post):
    task_dict=new_task.model_dump() # instead of dict() use model_dump()
    task_dict['id']=randrange(1,100000)
    my_tasks.append(task_dict)
    return {"task":task_dict}
