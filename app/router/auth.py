from fastapi import APIRouter, Depends, status, HTTPException, Response
from sqlalchemy.orm import Session

from .. import database, model, oauth2, schema
from .. import utils
from fastapi.security.oauth2 import OAuth2PasswordRequestForm

router= APIRouter(
    tags=['Authentication']
)

"""
OAuth2PasswordRequestForm is essentially a built-in replacement for your UserLogin model. It has its own internal logic to handle the incoming data.
Your class: Expects JSON with an email field.
OAuth2 Form: Expects Form Data with a username field."""
@router.post('/login', response_model= schema.Token)
# def login(user_credentials: schema.UserLogin, db: Session=Depends(database.get_db)):
def login(user_credentials: OAuth2PasswordRequestForm= Depends(), db: Session=Depends(database.get_db)):
    # OAuth2PasswordRequestForm have not email, it uses username & passwords,  it's job is to go into the Body of the request, find username and password, and pull them out.
    """strict format in the form-data format not in json for OAuth2PasswordRequestForm
    {
    "username":"indra",
    "password": "indra123"
    }"""
    user=db.query(model.User).filter(model.User.email== user_credentials.username).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail= "Invalid Credentials")
    if not utils.verify(user_credentials.password, user.password):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Invalid  credentials")
    # create token
    access_token=oauth2.create_access_token(data={"user_id": user.id}) # remember this is the data we put in payload so we can give anything like id, name....
    # In the world of JWTs, the Payload is the "backpack" of the token. It’s the middle section of that long encrypted string where you store the actual data
    #  The access_token is the Key you give the guest. They need to see it to use it, but they shouldn't let anyone else copy it!
    return {"access_token":access_token, "token_type":"bearer"}

