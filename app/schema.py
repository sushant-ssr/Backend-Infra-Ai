from pydantic import BaseModel

class Task_content(BaseModel):
    title: str
    content: str
    completed:bool=False # by default true even if don't provide anything it pretends to complete