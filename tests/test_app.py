import pytest

from app import main


@pytest.fixture
def client():
    main.tasks.clear()
    main.next_id = 1
    return main.app.test_client()

def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json() == {"status":"ok"}

def test_create_and_list_task(client):
    response = client.post("/tasks", json={"title": "Learn Docker"})
    assert response.status_code == 201
    assert response.get_json()["title"] == "Learn Docker"

    listed = client.get("/tasks").get_json()
    assert len(listed) == 1


def test_create_task_without_title(client):
    response = client.post("/tasks", json={})
    assert response.status_code == 400
