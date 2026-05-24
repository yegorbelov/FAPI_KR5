def test_create_task(client):
    response = client.post(
        "/tasks",
        json={
            "title": "Подготовить тесты",
            "description": "Написать тесты",
            "status": "todo",
            "priority": 4,
        },
        headers={"X-User-Id": "10"},
    )
    assert response.status_code == 201
    data = response.json()
    assert data["id"] == 1
    assert data["title"] == "Подготовить тесты"
    assert data["owner_id"] == 10


def test_create_task_short_title_returns_422(client):
    response = client.post(
        "/tasks",
        json={"title": "ab", "status": "todo", "priority": 1},
        headers={"X-User-Id": "10"},
    )
    assert response.status_code == 422


def test_create_task_without_user_id_returns_401(client):
    response = client.post(
        "/tasks",
        json={"title": "Valid title", "status": "todo", "priority": 1},
    )
    assert response.status_code == 401


def test_user_sees_only_own_tasks(client):
    client.post(
        "/tasks",
        json={"title": "Task user 10", "status": "todo", "priority": 1},
        headers={"X-User-Id": "10"},
    )
    client.post(
        "/tasks",
        json={"title": "Task user 20", "status": "todo", "priority": 1},
        headers={"X-User-Id": "20"},
    )

    response = client.get("/tasks", headers={"X-User-Id": "10"})
    assert response.status_code == 200
    tasks = response.json()
    assert len(tasks) == 1
    assert tasks[0]["title"] == "Task user 10"


def test_filter_tasks_by_status_and_min_priority(client):
    client.post(
        "/tasks",
        json={"title": "Todo low", "status": "todo", "priority": 1},
        headers={"X-User-Id": "10"},
    )
    client.post(
        "/tasks",
        json={"title": "Todo high", "status": "todo", "priority": 5},
        headers={"X-User-Id": "10"},
    )
    client.post(
        "/tasks",
        json={"title": "Done high", "status": "done", "priority": 5},
        headers={"X-User-Id": "10"},
    )

    response = client.get(
        "/tasks",
        params={"status": "todo", "min_priority": 4},
        headers={"X-User-Id": "10"},
    )
    assert response.status_code == 200
    tasks = response.json()
    assert len(tasks) == 1
    assert tasks[0]["title"] == "Todo high"


def test_update_task_status(client):
    create_response = client.post(
        "/tasks",
        json={"title": "Update me", "status": "todo", "priority": 2},
        headers={"X-User-Id": "10"},
    )
    task_id = create_response.json()["id"]

    response = client.patch(
        f"/tasks/{task_id}/status",
        json={"status": "done"},
        headers={"X-User-Id": "10"},
    )
    assert response.status_code == 200
    assert response.json()["status"] == "done"


def test_get_foreign_task_returns_404(client):
    create_response = client.post(
        "/tasks",
        json={"title": "Foreign task", "status": "todo", "priority": 1},
        headers={"X-User-Id": "10"},
    )
    task_id = create_response.json()["id"]

    response = client.get(f"/tasks/{task_id}", headers={"X-User-Id": "20"})
    assert response.status_code == 404


def test_delete_task(client):
    create_response = client.post(
        "/tasks",
        json={"title": "Delete me", "status": "todo", "priority": 1},
        headers={"X-User-Id": "10"},
    )
    task_id = create_response.json()["id"]

    response = client.delete(f"/tasks/{task_id}", headers={"X-User-Id": "10"})
    assert response.status_code == 204

    get_response = client.get(f"/tasks/{task_id}", headers={"X-User-Id": "10"})
    assert get_response.status_code == 404
