# this file holds utility functions:-  extract all the hashing logics and store it into own function

from passlib.context import CryptContext

pwd_context=CryptContext(schemes=["argon2"], deprecated='auto')
# schemes=["bcrypt"]:  tells the context to use the bcrypt algorithm as the primary method for hashing.
# deprecated='auto': This allows the system to identify old password hashes when a user logs in, so you can automatically re-hash them using the new, better algorithm without the user noticing.

# just creating the function that is called for hashing each time we call to avoid all these complex code
def hash_password(password: str):
    return pwd_context.hash(password)

# checking logic for if the hashed password matched or not for login process
def verify(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)