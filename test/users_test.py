from fastapi.testclient import TestClient
from app.main2 import app
from app import schema
from app.config import settings
from sqlalchemy import engine, create_engine
from sqlalchemy.orm import declarative_base # this declares your db schema (tables, columns) and python classes (obj) all in one place
from sqlalchemy.orm import sessionmaker
from app.database import get_db, Base

SQLALCHEMY_DATABASE_URL=f'postgresql://{settings.database_username}:{settings.database_password}@{settings.database_hostname}:{settings.database_port}/{settings.database_name}_test' 
#SQLALCHEMY_DATABASE_URL="postgresql://postgres:sushant@localhost:5432/fastapi_test"


# from sqlalchemy import URL

# url_object = URL.create(
#     "postgresql+psycopg2",
#     username="postgres",
#     password="sushant",  # plain (unescaped) text
#     host="localhost",
#     database="fastapi",
# )

engine=create_engine(SQLALCHEMY_DATABASE_URL) # engine factory to connect to database in sqlalchemy

Testing_SessionLocal=sessionmaker(autocommit=False, autoflush=False, bind=engine) # Session factory, Connect : Opens the door to the database.
# SessionLocal()- everytime we call it it crete new idetical session obj 
# autocommit=False- changes are not automatically saved to database after every single command
# autoflush=False- won't automatically push changes to db memory, if True: automatically syncing to db while preparing your data can lead to unexpected results 
# bond=engine- tells the sessions which database to talk to

Base.metadata.create_all(bind=engine) # this creates actual physical table in the database



# dependency: code with url of database can't talk to database without a session
# everytime we get a request, we are going to get a session, then SQL commands will be able to be send in database
def override_get_db():
    db=Testing_SessionLocal()
    try:
        yield db # While a return statement is a "Final Goodbye" (it ends the function and gives back a value), yield is a "Pause and Be Right Back."
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db 


client = TestClient(app)

def test_root():
    res= client.get("/")
    assert res.json().get("message") == "Hello world !"
    assert res.status_code == 200

def test_create_user():
    res=client.post("/users/", json={"email":"woman123@gmail.com", "password":"sushant"})
    new_user=schema.UserOut(**res.json())
    assert new_user.email=="woman123@gmail.com" # 1st remove from the database about this email or data
    assert res.status_code==201
