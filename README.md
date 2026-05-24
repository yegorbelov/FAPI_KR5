# FAPI KR5

## API-маршруты

### Задачи (`/tasks`)

- `POST /tasks` — создать задачу
- `GET /tasks` — список задач текущего пользователя
- `GET /tasks/{task_id}` — получить задачу
- `PATCH /tasks/{task_id}/status` — изменить статус задачи
- `DELETE /tasks/{task_id}` — удалить задачу

### Пользователи (`/users`)

- `GET /users/me` — текущий пользователь
- `GET /users/{user_id}` — пользователь по id

### Администратор (`/admin`)

- `GET /admin/stats` — статистика по задачам
- `DELETE /admin/tasks/{task_id}` — удалить любую задачу

### WebSocket и комнаты

- `WS /ws/rooms/{room_id}?username=...` — подключение к комнате
- `GET /rooms/{room_id}/users` — активные пользователи комнаты

### Другие

- `GET /health` — проверка состояния приложения

## Локальный запуск

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Приложение будет доступно по адресу: http://127.0.0.1:8000

Документация Swagger UI: http://127.0.0.1:8000/docs

## Запуск тестов

```bash
pytest
```

## Запуск в Docker

```bash
docker compose up --build
```

Проверка работы:

```bash
curl http://localhost:8000/tasks -H "X-User-Id: 10"
curl http://localhost:8000/health
```

## Авторизация

Для HTTP-запросов используйте заголовки:

```http
X-User-Id: 10
X-User-Role: user
```

Для маршрутов с админ правами установите `X-User-Role: admin`.
