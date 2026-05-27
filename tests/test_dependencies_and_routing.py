def test_get_current_user_me(client):
    response = client.get("/users/me", headers={"X-User-Id": "10", "X-User-Role": "user"})
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == 10
    assert data["role"] == "user"


def test_no_auth_header_401(client):
    response = client.get("/users/me")
    assert response.status_code == 401


def test_admin_access_stats(client):
    # Создаём несколько задач
    for i in range(3):
        client.post("/tasks", json={"title": f"Task {i}", "priority": i+1, "status": "todo"}, 
                    headers={"X-User-Id": "10"})
    
    # Админ получает статистику
    response = client.get("/admin/stats", headers={"X-User-Id": "1", "X-User-Role": "admin"})
    assert response.status_code == 200
    data = response.json()
    assert data["total_tasks"] == 3
    assert "by_status" in data


def test_user_cannot_access_admin(client):
    response = client.get("/admin/stats", headers={"X-User-Id": "10", "X-User-Role": "user"})
    assert response.status_code == 403


def test_user_cannot_delete_foreign_task(client):
    # Создаём задачу для пользователя 20
    create = client.post("/tasks", json={"title": "Foreign", "priority": 1}, 
                         headers={"X-User-Id": "20"})
    task_id = create.json()["id"]
    
    # Пользователь 10 пытается удалить
    response = client.delete(f"/tasks/{task_id}", headers={"X-User-Id": "10"})
    assert response.status_code == 404


def test_admin_can_delete_any_task(client):
    # Создаём задачу для пользователя 20
    create = client.post("/tasks", json={"title": "ToDelete", "priority": 1}, 
                         headers={"X-User-Id": "20"})
    task_id = create.json()["id"]
    
    # Админ удаляет
    response = client.delete(f"/admin/tasks/{task_id}", 
                            headers={"X-User-Id": "1", "X-User-Role": "admin"})
    assert response.status_code == 204
    
    # Задача действительно удалена
    response = client.get(f"/tasks/{task_id}", headers={"X-User-Id": "20"})
    assert response.status_code == 404


def test_health_endpoint(client):
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"