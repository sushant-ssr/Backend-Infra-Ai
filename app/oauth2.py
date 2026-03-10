import jwt
from datetime import datetime, timedelta, timezone

 
# SECRET_KEY
# Alogrithm
# Expiration_time

# SECRET_KEY="22a8305a831cad414a4be68a992e7d99b3b29a5c48a1e85dfb10a0d82d9e9def"

SECRET_KEY="this-is-my-secret-key"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES=30

def create_access_token(data: dict):
    to_encode=data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp":expire})

    encode_jwt=jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

    return encode_jwt
