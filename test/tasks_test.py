from app import schema #
import pytest
def test_get_all_tasks(authorized_client, test_tasks):
    res= authorized_client.get("/tasks/")
    def validate(task):
        return schema.TaskOut(**task)
    task_map= map(validate, res.json())
    task_list= list(task_map)
    assert len(res.json())==len(test_tasks)
    assert res.status_code == 200


def test_unauthorized_user_get_one_tasks(client, test_tasks):
    res =client.get(f"/tasks/{test_tasks[0].id}")
    assert res.status_code == 401

def test_get_one_task_not_exist(authorized_client, test_tasks):
    res =authorized_client.get(f"/tasks/8888")
    assert res.status_code == 404

def test_get_one_task(authorized_client, test_tasks):
    res=authorized_client.get(f"/tasks/{test_tasks[0].id}")
    print("......")
    print(res.json())
    tasks= schema.TaskOut(**res.json())
    assert tasks.Task.content == test_tasks[0].content
    assert tasks.Task.title == test_tasks[0].title

@pytest.mark.parametrize("title, content, completed", [
    ("Coding","Complete Testing section", True), ("Think Projects", "Pitch ideas", False), ("Plan for visit", "Visiting zoo", False)
])
def test_create_task(authorized_client, test_user, title, content, completed):
    res = authorized_client.post("/tasks/", json={
        "title": title, "content": content, "completed": completed
    })
    new_task=schema.Response_task(**res.json())
    assert new_task.title == title
    assert new_task.content == content
    assert new_task.completed == completed
    assert new_task.owner_id == test_user['id']
    assert res.status_code == 201


def test_unauthorized_user_create_task(client, test_user, test_tasks):
    res= client.post("/tasks/", json={"title":"adsfssf", "content":"DFSFD"})
    assert res.status_code == 401

def test_unuthorized_delete_task(client, test_tasks, test_user):
    res = client.delete(f"/tasks/{test_tasks[0].id}")
    assert res.status_code == 401

def test_delete_tasks_success(authorized_client, test_tasks, test_user):
    res = authorized_client.delete(f"/tasks/{test_tasks[0].id}")
    assert res.status_code == 200
    
def test_delete_tasks_not_exist(authorized_client, test_tasks, test_user):
    res = authorized_client.delete(f"/tasks/505050")
    assert res.status_code == 404


def test_update_tasks(authorized_client, test_user, test_tasks):
    data = {
        "title" : "updated title",
        "content" : "The content that is updated is nice",
        "completed" : True
    }
    res = authorized_client.put(f"/tasks/{test_tasks[0].id}", json = data)
    updated_tasks = schema.Task_content(**res.json())
    assert res.status_code == 200
    assert updated_tasks.title == data['title']
    assert updated_tasks.content == data['content']

def test_unuthorized_update_task(client, test_tasks, test_user):
    res = client.put(f"/tasks/{test_tasks[0].id}")
    assert res.status_code == 401

def test_update_tasks_not_exist(authorized_client, test_tasks, test_user):
    data = {
        "title" : "updated title",
        "content" : "The content that is updated is nice",
        "completed" : True
    }
    res = authorized_client.put(f"/tasks/505050", json = data)
    assert res.status_code == 404