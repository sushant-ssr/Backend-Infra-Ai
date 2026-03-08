from pydantic import BaseModel

class Task_content(BaseModel):
    title: str
    content: str
    completed:bool # by default false even if don't provide anything it pretends to incomplete


class Response_task(Task_content):
    pass 
    # looks similar to Task_content but in postman we saw Task_content provided even time and id to which is not important for the users

    class Config:
        from_attributes=True
        # Objects vs. Dictionaries: SQLAlchemy returns Objects (where you access data like task.title). Pydantic usually expects Dictionaries (like task["title"]). This setting tells Pydantic: "It’s okay to read data using dots (attributes) instead of brackets."