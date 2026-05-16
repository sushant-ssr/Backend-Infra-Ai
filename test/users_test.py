from app import schema
import pytest
from jose import jwt
from app.config import settings

# def test_root(client):
#     res= client.get("/")
#     assert res.json().get("message") == "Hello world !"
#     assert res.status_code == 200



def test_create_user(client):
    res=client.post("/users/", json={"email":"woman123@gmail.com", "password":"sushant"})
    new_user=schema.UserOut(**res.json())
    assert new_user.email=="woman123@gmail.com" # 1st remove from the database about this email or data
    assert res.status_code==201

def test_login_user(client, test_user):
    res=client.post("/login", data={"username":test_user['email'], "password":test_user['password']}) # why data instead of json? beacuse in postman we input data for login through Body-form-data
    login_res=schema.Token(**res.json())
    payload=jwt.decode(login_res.access_token, settings.secret_key, settings.algorithm) # checks signature -> check expiry
    id=payload.get("user_id")
    assert id == test_user['id']
    assert login_res.token_type=="bearer"
    assert res.status_code==200
    

@pytest.mark.parametrize("email, password, status_code", [
    ('raut@gmail.com','password12', 403), ('wrong.com', 'passss', 403), (None, 'passssesss',422)
])
def test_incorrect_login(test_user, client, email, password, status_code):
    res = client.post("/login", data={"username": email, "password": password})
    assert res.status_code == status_code
    # assert res.json().get("detail") == "Invalid credentials"