# this gonna handle our database connection

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base # this declares your db schema (tables, columns) and python classes (obj) all in one place
from sqlalchemy.orm import sessionmaker
from .config import settings 

SQLALCHEMY_DATABASE_URL=f'postgresql://{settings.database_username}:{settings.database_password}@{settings.database_hostname}:{settings.database_port}/{settings.database_name}'

# from sqlalchemy import URL

# url_object = URL.create(
#     "postgresql+psycopg2",
#     username="postgres",
#     password="sushant",  # plain (unescaped) text
#     host="localhost",
#     database="fastapi",
# )

engine=create_engine(SQLALCHEMY_DATABASE_URL) # engine factory to connect to database in sqlalchemy

SessionLocal=sessionmaker(autocommit=False, autoflush=False, bind=engine) # Session factory, Connect : Opens the door to the database.
# SessionLocal()- everytime we call it it crete new idetical session obj 
# autocommit=False- changes are not automatically saved to database after every single command
# autoflush=False- won't automatically push changes to db memory, if True: automatically syncing to db while preparing your data can lead to unexpected results 
# bond=engine- tells the sessions which database to talk to

Base= declarative_base() # glue between python class and table 

# dependency: code with url of database can't talk to database without a session
# everytime we get a request, we are going to get a session, then SQL commands will be able to be send in database
def get_db():
    db=SessionLocal()
    try:
        yield db # While a return statement is a "Final Goodbye" (it ends the function and gives back a value), yield is a "Pause and Be Right Back."
    finally:
        db.close()