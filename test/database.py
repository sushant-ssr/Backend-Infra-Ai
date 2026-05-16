# from fastapi.testclient import TestClient
# from app.main2 import app
# from app import schema
# from app.config import settings
# from sqlalchemy import engine, create_engine
# from sqlalchemy.orm import declarative_base # this declares your db schema (tables, columns) and python classes (obj) all in one place
# from sqlalchemy.orm import sessionmaker
# from app.database import get_db, Base
# import pytest

# SQLALCHEMY_DATABASE_URL=f'postgresql://{settings.database_username}:{settings.database_password}@{settings.database_hostname}:{settings.database_port}/{settings.database_name}_test' 
# #SQLALCHEMY_DATABASE_URL="postgresql://postgres:sushant@localhost:5432/fastapi_test"


# # from sqlalchemy import URL

# # url_object = URL.create(
# #     "postgresql+psycopg2",
# #     username="postgres",
# #     password="sushant",  # plain (unescaped) text
# #     host="localhost",
# #     database="fastapi",
# # )

# engine=create_engine(SQLALCHEMY_DATABASE_URL) # engine factory to connect to database in sqlalchemy

# Testing_SessionLocal=sessionmaker(autocommit=False, autoflush=False, bind=engine) # Session factory, Connect : Opens the door to the database.
# # SessionLocal()- everytime we call it it crete new idetical session obj 
# # autocommit=False- changes are not automatically saved to database after every single command
# # autoflush=False- won't automatically push changes to db memory, if True: automatically syncing to db while preparing your data can lead to unexpected results 
# # bond=engine- tells the sessions which database to talk to



# @pytest.fixture(scope="module") # scope= "module": this helps to retain the destroy of databases after completion of all module at last
# def session():
#     Base.metadata.drop_all(bind=engine) # after the code runs we can drop table
#     Base.metadata.create_all(bind=engine) # this creates actual physical table in the database
#     # run out code before we run out test
#     db=Testing_SessionLocal()
#     try:
#         yield db # While a return statement is a "Final Goodbye" (it ends the function and gives back a value), yield is a "Pause and Be Right Back."
#     finally:
#         db.close()

# # client = TestClient(app) this works by fixture now

# # 1. This decorator tells pytest that this function is a reusable test dependency.
# #    By default, this fixture runs fresh before every single test function that requests it.
# @pytest.fixture(scope="module")
# def client(session):
#     def override_get_db():
#         try:
#             yield session # yield is a "Pause and Be Right Back."
#         finally:
#             session.close()
#      # 2. SETUP PHASE: Everything before the 'yield' keyword executes FIRST.
#     #    This is where you initialize database connections, seed data, or configure test clients.
#     #    In this case, it initializes the HTTP client for your application.
#     app.dependency_overrides[get_db] = override_get_db 
#     yield TestClient(app)
#     # 1. drop all the tables 2. Create table 3. runs the test  # benefit of doing this we can see the currents tates of the db