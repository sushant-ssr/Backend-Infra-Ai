import jwt
from jose import JWTError
from datetime import datetime, timedelta, timezone

from app import database, model
from . import schema
from sqlalchemy.orm import Session
from fastapi import Depends, status , HTTPException
from fastapi.security import OAuth2PasswordBearer # OAuth2PasswordBearer is a utility class from FastAPI that handles the "handshake" between your API and the user's browser (or tools like Swagger UI). Think of it as a security guard that checks every person entering a building to see if they have a specific badge (the Token).
from .config import settings

oauth2_schema = OAuth2PasswordBearer(tokenUrl='login') # tokenUrl='login'? This is just a pointer (an address). It tells the Swagger UI: "Hey, if a user clicks 'Authorize' and types in their username/password, send that data to the /login URL to get a token back." It doesn't create the login logic for you; it just tells the documentation where your login function lives.
# it ACTUALLY does: Extracts token from request , It does not verify token  or authenticate user: Authorization: Bearer <token>

# SECRET_KEY
# Alogrithm
# Expiration_time

#SECRET_KEY="this-is-my-secret-key"

SECRET_KEY=settings.secret_key
ALGORITHM = settings.algorithm
ACCESS_TOKEN_EXPIRE_MINUTES=settings.access_token_expire_minutes

# creates access token: This function takes User Data → Adds an Expiry Date → Signs it with a Secret Key → Returns a secure string.
# takes user data (like user_id) -> adds expiry -> signs it (using Secret key and algorithm)-> return token
def create_access_token(data: dict):
    to_encode=data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp":expire})

    encode_jwt=jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

    return encode_jwt

# Checks access function to verify access token if token is still valid or has already expired
# validated token -> extract user_id, only validate token nothing more
def verify_access_token(token: str, credentials_exception):
    try:
        payload=jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM]) # checks signature -> check expiry
        id= str(payload.get("user_id")) # extract user info
        if id is None:
            raise credentials_exception
        token_data= schema.TokenData(id=id) # this all about validating the token if it matches specific toekn schema (Validates structure using Pydantic)

    except JWTError:
        raise credentials_exception
    return token_data # it is just a id


# works as the secutity guard in every HTTP  methods so we added dependency  in each parameter of function in task.py
# extract token from request-> verify token -> fetch user from DB -> return user
def get_current_user(token: str = Depends(oauth2_schema), db: Session= Depends(database.get_db)): 
    # token: str = Depends(oauth2_schema)-> Authorization: Bearer <token> is a digital "keycard" that tells a server you have permission to access its data.
    # it's going to verify the token is correct by calling the verify access token. it's going to extract the id and we can also have it automatically fetch the user from database  and then add it into parameter into our path operation function
    credentials_exception = HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,  detail="COULD NOT VALIDATE CREDENTIALS", headers={"WWW-Authenticate": "Bearer"})

    # we request to database for fetching user in protected routes
    token_data=verify_access_token(token, credentials_exception) # gets token_data.id
    user= db.query(model.User).filter(model.User.id==token_data.id).first() # token only gives ID, but this provide full user data
    return user
# 1. Check id badge from the token of request header
# 2. verify badge using that verify_access_token() and retrive the info based on user id
# 3. handover the info

"""
Separation of Concerns
- verify_access_token: Only cares about JWT math (is the signature valid? is it expired?). It doesn't care about your database or FastAPI’s web logic.
- get_current_user: Is the Bridge. It takes the token from the header, asks the verifier if it’s legit, and then decides if that user is allowed into the app.
"""    
"""
# Full flow
1. User sends username/password
2. you verify credential
3. call create_access_token({"user_id: user.id"})
4. return token
internally
5. get_current_user() runs automatically
6. extract token
7. call verify_access_token()
8. get user_id
9. fetch user from DB
10 pass user to the route
"""