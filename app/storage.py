class TaskStorage:
    def __init__(self) -> None:
        self._tasks: dict[int, dict] = {}
        self._next_id = 1

    def clear(self) -> None:
        self._tasks.clear()
        self._next_id = 1

    def create(self, data: dict, owner_id: int) -> dict:
        task = {**data, "id": self._next_id, "owner_id": owner_id}
        self._tasks[self._next_id] = task
        self._next_id += 1
        return task

    def get_all(
        self,
        owner_id: int,
        status: str | None = None,
        min_priority: int | None = None,
    ) -> list[dict]:
        tasks = [t for t in self._tasks.values() if t["owner_id"] == owner_id]
        if status is not None:
            tasks = [t for t in tasks if t["status"] == status]
        if min_priority is not None:
            tasks = [t for t in tasks if t["priority"] >= min_priority]
        return tasks

    def get_by_id(self, task_id: int) -> dict | None:
        return self._tasks.get(task_id)

    def update_status(self, task_id: int, status: str) -> dict | None:
        task = self._tasks.get(task_id)
        if task is None:
            return None
        task["status"] = status
        return task

    def delete(self, task_id: int) -> bool:
        if task_id not in self._tasks:
            return False
        del self._tasks[task_id]
        return True

    def get_stats(self) -> dict:
        by_status = {"todo": 0, "in_progress": 0, "done": 0}
        for task in self._tasks.values():
            by_status[task["status"]] += 1
        return {"total_tasks": len(self._tasks), "by_status": by_status}


storage = TaskStorage()
