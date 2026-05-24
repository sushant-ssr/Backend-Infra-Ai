# this is considered as not managed code for the path operation so we make the router with these codes into task.py and user.py
# done using sqlalchemy
from fastapi import FastAPI

from app.router import auth, task, user
from . import model
from .database import engine
from .router import vote
from .config import settings
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

# this is no longer needed as we use alembic creates table now so no longer needed this
# model.Base.metadata.create_all(bind=engine) # this creates actual physical table in the database

@asynccontextmanager
async def lifespan(app: FastAPI):
    # This runs ONLY when the server starts up (not during pytest discovery)
    model.Base.metadata.create_all(bind=engine)
    yield

app=FastAPI(lifespan=lifespan)
@app.get("/")
def root():
    return {"message":"Hello world !"}

#origins=["https://www.google.com"] # if we want to make google to talk to this
origins=["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# this router is created the every code written here is managed to another folder and this router routes the road to that file and runs programs, this made codes looks minimal and more managed than before
app.include_router(task.router)
app.include_router(user.router)
app.include_router(auth.router)
app.include_router(vote.router)


