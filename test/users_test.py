from app import schema
from .database import client, session
def test_root(client):
    res= client.get("/")
    assert res.json().get("message") == "Hello world !"
    assert res.status_code == 200

def test_create_user(client):
    res=client.post("/users/", json={"email":"woman123@gmail.com", "password":"sushant"})
    new_user=schema.UserOut(**res.json())
    assert new_user.email=="woman123@gmail.com" # 1st remove from the database about this email or data
    assert res.status_code==201
