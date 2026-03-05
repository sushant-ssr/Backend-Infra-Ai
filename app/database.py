# this gonna handle our database connection

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase # this declares your db schema (tables, columns) and python classes (obj) all in one place
from sqlalchemy.orm import sessionmaker

SQLALCHEMY_DATABASE_URL='postgresql+psycopg2://postgres:sushant@localhost/fastapi'

# from sqlalchemy import URL

# url_object = URL.create(
#     "postgresql+pg8000",
#     username="dbuser",
#     password="kx@jj5/g",  # plain (unescaped) text
#     host="pghost10",
#     database="appdb",
# )

engine=create_engine(SQLALCHEMY_DATABASE_URL)

SessionLocal=sessionmaker(autocommit=False, autoflush=False, bind=engine) # Session factory
# SessionLocal()- everytime we call it it crete new idetical session obj 
# autocommit=False- changes are not automatically saved to database after every single command
# autoflush=False- won't automatically push changes to db memory, if True: automatically syncing to db while preparing your data can lead to unexpected results 
# bond=engine- tells the sessions which database to talk to

Base= DeclarativeBase()

