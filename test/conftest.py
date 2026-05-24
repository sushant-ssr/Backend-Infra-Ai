from fastapi.testclient import TestClient
from app.main2 import app
from app import schema
from app.config import settings
from sqlalchemy import engine, create_engine
from sqlalchemy.orm import declarative_base # this declares your db schema (tables, columns) and python classes (obj) all in one place
from sqlalchemy.orm import sessionmaker
from app.database import get_db, Base
import pytest
from app.oauth2 import create_access_token
from app import model

SQLALCHEMY_DATABASE_URL=f'postgresql://{settings.database_username}:{settings.database_password}@{settings.database_hostname}:{settings.database_port}/{settings.database_name}_test' 
#SQLALCHEMY_DATABASE_URL="postgresql://postgres:sushant@localhost:5432/fastapi_test"


# engine=create_engine(SQLALCHEMY_DATABASE_URL) # engine factory to connect to database in sqlalchemy

Testing_SessionLocal=sessionmaker(autocommit=False, autoflush=False, bind=engine) # Session factory, Connect : Opens the door to the database.
# SessionLocal()- everytime we call it it crete new idetical session obj 
# autocommit=False- changes are not automatically saved to database after every single command
# autoflush=False- won't automatically push changes to db memory, if True: automatically syncing to db while preparing your data can lead to unexpected results 
# bond=engine- tells the sessions which database to talk to



@pytest.fixture(scope="function") # scope= "module": this helps to retain the destroy of databases after completion of all module at last
def session():
    Base.metadata.drop_all(bind=engine) # after the code runs we can drop table
    Base.metadata.create_all(bind=engine) # this creates actual physical table in the database
    # run out code before we run out test
    db=Testing_SessionLocal()
    try:
        yield db # While a return statement is a "Final Goodbye" (it ends the function and gives back a value), yield is a "Pause and Be Right Back."
    finally:
        db.close()

# client = TestClient(app) this works by fixture now

# 1. This decorator tells pytest that this function is a reusable test dependency.
#    By default, this fixture runs fresh before every single test function that requests it.
@pytest.fixture(scope="function")
def client(session):
    def override_get_db():
        try:
            yield session # yield is a "Pause and Be Right Back."
        finally:
            session.close()
     # 2. SETUP PHASE: Everything before the 'yield' keyword executes FIRST.
    #    This is where you initialize database connections, seed data, or configure test clients.
    #    In this case, it initializes the HTTP client for your application.
    app.dependency_overrides[get_db] = override_get_db 
    yield TestClient(app)
    # 1. drop all the tables 2. Create table 3. runs the test  # benefit of doing this we can see the currents tates of the db


# Creates a User: It automatically sends a POST request to your /users/ API endpoint with a sample email and password

# Fixture runs first: Creates user -> Modifies data -> Hands it over.
# Test runs second: Uses that ready-made user data to test other features (like liking a post, buying an item, or logging out).
@pytest.fixture # The test_user fixture acts as a setup helper that runs before your actual test. It handles the boring, repetitive work of preparing test data so your actual tests stay clean and short.
def test_user(client):
    user_data= {"email": "raut@gmail.com", "password": "password123"}
    res = client.post("/users/", json=user_data)
    assert res.status_code==201
    print(res.json())
    new_user=res.json()
    new_user['password']=user_data['password'] # Appends the Password: Because secure backends hash passwords and do not return them in plain text, this line new_user['password']=user_data['password'] manually adds the plain-text password back into the dictionary.
    return new_user



@pytest.fixture
def token(test_user):
    return create_access_token({"user_id": test_user['id']})

# basically what it is doing is that took the normal client and adding specific header that we get from the token fixture
@pytest.fixture
def authorized_client(client, token): # what this does is that it make client authorized which we used  'client' was not authorized
    client.headers= {
        **client.headers, "Authorization": f"Bearer {token}"
    }
    return client


@pytest.fixture
def test_tasks(test_user,session):
    task_data = [
        {
            "title": "1st title",
            "content": " 1st title",
            "owner_id": test_user['id']
        },
        {
            "title": "2nd title",
            "content": "2nd title",
            "owner_id": test_user['id']
        },
        {
            "title": "3rd title",
            "content": "3rd title",
            "owner_id": test_user['id']
        }
    ]

    def create_tasks_func(task):
        return model.Task(**task)
    
    task_map= map(create_tasks_func, task_data)

    task=list(task_map)
    session.add_all(task)
    # session.add_all([model.Task(title = "1st title", content= " 1st content", owner_id= test_user['id']),
    #                  model.Task(title = "2nd title", content= " 2nd content", owner_id= test_user['id']),
    #                  model.Task(title = "3rd title", content= " 3rd content", owner_id= test_user['id'])
    #                  ]) # this is hard coded i can use map for this
    session.commit()
    tasks=session.query(model.Task).all()
    return tasks