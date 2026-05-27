def test_create_task_success(client):
    response = client.post(
        "/tasks",
        json={
            "title": "Подготовить тесты",
            "description": "Написать интеграционные тесты",
            "status": "todo",
            "priority": 4
        },
        headers={"X-User-Id": "10"}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Подготовить тесты"
    assert data["owner_id"] == 10
    assert "id" in data


def test_create_task_short_title(client):
    response = client.post(
        "/tasks",
        json={"title": "OK", "priority": 1},  # title < 3 символов
        headers={"X-User-Id": "10"}
    )
    assert response.status_code == 422


def test_create_task_no_auth(client):
    response = client.post("/tasks", json={"title": "Test", "priority": 1})
    assert response.status_code == 401


def test_get_own_tasks_only(client):
    client.post("/tasks", json={"title": "My task", "priority": 1}, 
                headers={"X-User-Id": "10"})
    client.post("/tasks", json={"title": "Other task", "priority": 1}, 
                headers={"X-User-Id": "20"})
    
    response = client.get("/tasks", headers={"X-User-Id": "10"})
    tasks = response.json()
    assert len(tasks) == 1
    assert tasks[0]["title"] == "My task"


def test_filter_tasks(client):
    # ❗ title должен быть >= 3 символов, иначе Pydantic вернет 422
    client.post("/tasks", json={"title": "Task One", "priority": 2, "status": "todo"}, 
                headers={"X-User-Id": "10"})
    client.post("/tasks", json={"title": "Task Two", "priority": 5, "status": "done"}, 
                headers={"X-User-Id": "10"})
    
    # Фильтр по статусу
    response = client.get("/tasks?status=done", headers={"X-User-Id": "10"})
    assert len(response.json()) == 1
    
    # Фильтр по приоритету
    response = client.get("/tasks?min_priority=4", headers={"X-User-Id": "10"})
    assert len(response.json()) == 1


def test_update_task_status(client):
    create = client.post("/tasks", json={"title": "Test", "priority": 1}, 
                         headers={"X-User-Id": "10"})
    task_id = create.json()["id"]
    
    response = client.patch(
        f"/tasks/{task_id}/status",
        json={"status": "done"},
        headers={"X-User-Id": "10"}
    )
    assert response.status_code == 200
    assert response.json()["status"] == "done"


def test_get_foreign_task_404(client):
    create = client.post("/tasks", json={"title": "Foreign", "priority": 1}, 
                         headers={"X-User-Id": "20"})
    task_id = create.json()["id"]
    
    response = client.get(f"/tasks/{task_id}", headers={"X-User-Id": "10"})
    assert response.status_code == 404


def test_delete_task_success(client):
    create = client.post("/tasks", json={"title": "ToDelete", "priority": 1}, 
                         headers={"X-User-Id": "10"})
    task_id = create.json()["id"]
    
    response = client.delete(f"/tasks/{task_id}", headers={"X-User-Id": "10"})
    assert response.status_code == 204
    
    response = client.get(f"/tasks/{task_id}", headers={"X-User-Id": "10"})
    assert response.status_code == 404