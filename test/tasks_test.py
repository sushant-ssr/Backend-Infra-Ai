from app import schema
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
    assert tasks.Task.id == test_tasks[0].id
    assert tasks.Task.content == test_tasks[0].content
    assert tasks.Task.title == test_tasks[0].title

# @pytest.mark.parametrize("num1, num2, expected", [
#     (4,7,11), (1,2,3), (10,34,44)
# ])
# def test_create_task(authorized_client, test_user):
#     res = authorized_client.post("/tasks/", )