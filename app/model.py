# every model reresents tables in our database
from .database import Base
from sqlalchemy import Column, Integer, String, Boolean, DateTime

class Task(Base): # Task extending Base
    __tablename__="tasks"
    # define all the columns
    id= Column(Integer,primary_key=True, nullable=False)
    title=Column(String, nullable=False)
    content=Column(String, nullable= False)
    completed=Column(Boolean, default= False)
    
