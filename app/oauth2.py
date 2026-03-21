import jwt
from jose import JWTError
from datetime import datetime, timedelta, timezone
from . import schema, database, model
from sqlalchemy.orm import Session
from fastapi import Depends, status , HTTPException
from fastapi.security import OAuth2PasswordBearer # OAuth2PasswordBearer is a utility class from FastAPI that handles the "handshake" between your API and the user's browser (or tools like Swagger UI). Think of it as a security guard that checks every person entering a building to see if they have a specific badge (the Token).
from .config import settings

oauth2_schema = OAuth2PasswordBearer(tokenUrl='login') # tokenUrl='login'? This is just a pointer (an address). It tells the Swagger UI: "Hey, if a user clicks 'Authorize' and types in their username/password, send that data to the /login URL to get a token back." It doesn't create the login logic for you; it just tells the documentation where your login function lives.
 
# SECRET_KEY
# Alogrithm
# Expiration_time

#SECRET_KEY="this-is-my-secret-key"

SECRET_KEY=settings.secret_key
ALGORITHM = settings.algorithm
ACCESS_TOKEN_EXPIRE_MINUTES=settings.access_token_expire_minutes

# creates access token
def create_access_token(data: dict):
    to_encode=data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp":expire})

    encode_jwt=jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

    return encode_jwt

# Checks access function to verify access token if token is still valid or has already expired
def verify_access_token(token: str, credentials_exception):
    try:
        payload=jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        id= str(payload.get("user_id"))
        if id is None:
            raise credentials_exception
        token_data= schema.TokenData(id=id) # this all about validating the token if it matches specific toekn schema
    except JWTError:
        raise credentials_exception
    return token_data # it is just a id


# works as the secutity guard in every HTTP  methods so we added dependency  in each parameter of function in task.py
def get_current_user(token: str = Depends(oauth2_schema), db: Session= Depends(database.get_db)): # it's going to verify the token is correct by calling the verify access token. it's going to extract the id and we can also have it automatically fetch the user from database  and then add it into parameter into our path operation function
    credentials_exception = HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,  detail="COULD NOT VALIDATE CREDENTIALS", headers={"WWW-Authenticate": "Bearer"})

    # we request to database for fetching user in protected routes
    token_data=verify_access_token(token, credentials_exception)
    user= db.query(model.User).filter(model.User.id==token_data.id).first()
    return user
# 1. Check id badge from the token of request header
# 2. verify badge using that verify_access_token() and retrive the info based on user id
# 3. handover the info

"""
Separation of Concerns
- verify_access_token: Only cares about JWT math (is the signature valid? is it expired?). It doesn't care about your database or FastAPI’s web logic.
- get_current_user: Is the Bridge. It takes the token from the header, asks the verifier if it’s legit, and then decides if that user is allowed into the app.
"""    
