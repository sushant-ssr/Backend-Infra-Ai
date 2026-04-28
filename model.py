# every model reresents tables in our database
from .database import Base
from sqlalchemy import Column, Integer, String, Boolean, ForeignKey
from sqlalchemy.sql.sqltypes import TIMESTAMP
from sqlalchemy.sql.expression import text
from sqlalchemy.orm import relationship

class Task(Base): # Task extending Base
    __tablename__="tasks"
    # define all the columns
    id= Column(Integer,primary_key=True, nullable=False)
    title=Column(String, nullable=False)
    content=Column(String, nullable= False)
    completed=Column(Boolean, server_default= 'FALSE', nullable=False) # one thing this sqlalchemy doesn't work for modifying the database, we have to delete and reconnect, so for this alembic is develop to modify and migrate the database
    created_at=Column(TIMESTAMP(timezone=True), nullable=False, server_default=text('now()')) 
    owner_id= Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False) # cascade: when we delete the foreign key or parent table, then the contents of that connected child table 
    owner = relationship("User")
""""
In your database, you already have a Foreign Key (owner_id). That is just a number (like 5). A number doesn't tell you the user's name or email.
A Relationship tells Python: "Hey, whenever I have a Task, go find the full User profile that matches that ID."

having foreign key only help to have id and need extra query for user info but with relationship() we can directly have the user info
"""

class User(Base):
    __tablename__="users"
    id= Column(Integer,primary_key=True, nullable=False)
    email=Column(String, nullable=False, unique=True)
    password=Column(String, nullable=False)
    created_at=Column(TIMESTAMP(timezone=True), nullable=False, server_default=text('now()')) 


# creating table for the votes table that assuming that task of any individual can be seen by other and vote/ like them
class Votes(Base):
    __tablename__="votes"
    user_id=Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    task_id=Column(Integer, ForeignKey("tasks.id", ondelete="CASCADE"), primary_key=True)