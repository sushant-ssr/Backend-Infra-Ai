import jwt
from jose import JWTError
from datetime import datetime, timedelta, timezone
from . import schema 
from fastapi import Depends, status , HTTPException
from fastapi.security import OAuth2PasswordBearer # OAuth2PasswordBearer is a utility class from FastAPI that handles the "handshake" between your API and the user's browser (or tools like Swagger UI). Think of it as a security guard that checks every person entering a building to see if they have a specific badge (the Token).


oauth2_schema = OAuth2PasswordBearer(tokenUrl='login') # tokenUrl='login'? This is just a pointer (an address). It tells the Swagger UI: "Hey, if a user clicks 'Authorize' and types in their username/password, send that data to the /login URL to get a token back." It doesn't create the login logic for you; it just tells the documentation where your login function lives.
 
# SECRET_KEY
# Alogrithm
# Expiration_time

# SECRET_KEY="22a8305a831cad414a4be68a992e7d99b3b29a5c48a1e85dfb10a0d82d9e9def"

SECRET_KEY="this-is-my-secret-key"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES=30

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
    return token_data

def get_current_user(token: str = Depends(oauth2_schema)): # it's going to verify the token is correct by calling the verify access token. it's going to extract the id and we can also have it automatically fetch the user from database  and then add it into parameter into our path operation function
    credentials_exception = HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,  detail="COULD NOT VALIDATE CREDENTIALS", headers={"WWW-Authenticate": "Bearer"})
    return verify_access_token(token, credentials_exception)

# User sends a request with a Token. FastAPI gives that Token to get_current_user. verify_access_token checks if it's real. If yes, it returns the user_id.

    

