def test_users_me_returns_current_user(client):
    response = client.get(
        "/users/me",
        headers={"X-User-Id": "10", "X-User-Role": "user"},
    )
    assert response.status_code == 200
    assert response.json() == {"id": 10, "role": "user"}


def test_missing_user_id_returns_401(client):
    response = client.get("/users/me")
    assert response.status_code == 401


def test_regular_user_cannot_access_admin_stats(client):
    response = client.get(
        "/admin/stats",
        headers={"X-User-Id": "10", "X-User-Role": "user"},
    )
    assert response.status_code == 403


def test_admin_gets_stats(client):
    client.post(
        "/tasks",
        json={"title": "Task one", "status": "todo", "priority": 1},
        headers={"X-User-Id": "10"},
    )
    client.post(
        "/tasks",
        json={"title": "Task two", "status": "done", "priority": 2},
        headers={"X-User-Id": "20"},
    )

    response = client.get(
        "/admin/stats",
        headers={"X-User-Id": "1", "X-User-Role": "admin"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["total_tasks"] == 2
    assert data["by_status"]["todo"] == 1
    assert data["by_status"]["done"] == 1


def test_user_cannot_delete_foreign_task(client):
    create_response = client.post(
        "/tasks",
        json={"title": "Foreign task", "status": "todo", "priority": 1},
        headers={"X-User-Id": "10"},
    )
    task_id = create_response.json()["id"]

    response = client.delete(f"/tasks/{task_id}", headers={"X-User-Id": "20"})
    assert response.status_code == 404


def test_admin_can_delete_foreign_task(client):
    create_response = client.post(
        "/tasks",
        json={"title": "Foreign task", "status": "todo", "priority": 1},
        headers={"X-User-Id": "10"},
    )
    task_id = create_response.json()["id"]

    response = client.delete(
        f"/admin/tasks/{task_id}",
        headers={"X-User-Id": "1", "X-User-Role": "admin"},
    )
    assert response.status_code == 204


def test_swagger_routes_grouped_by_tags(client):
    response = client.get("/openapi.json")
    assert response.status_code == 200
    paths = response.json()["paths"]

    task_ops = paths["/tasks"]["get"]
    assert "tasks" in task_ops["tags"]

    user_ops = paths["/users/me"]["get"]
    assert "users" in user_ops["tags"]

    admin_ops = paths["/admin/stats"]["get"]
    assert "admin" in admin_ops["tags"]
