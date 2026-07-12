from src.app.services import task_service


def _resolve_task_id(endpoint: str, params: dict) -> int:
    parts = endpoint.rstrip("/").split("/")
    if len(parts) >= 3 and parts[-1].isdigit():
        return int(parts[-1])
    return int(params["task_id"])


def execute_instruction(instruction: dict):
    endpoint = instruction["endpoint"].rstrip("/")
    method = instruction["method"].upper()
    params = instruction.get("params", {})

    if method == "GET" and endpoint == "/tasks":
        return task_service.get_all_tasks()

    if method == "POST" and endpoint == "/tasks":
        return task_service.create_task(
            params["title"],
            params.get("done", False),
        )

    if method == "PUT" and endpoint.startswith("/tasks"):
        task_id = _resolve_task_id(endpoint, params)
        task = task_service.replace_task(task_id, params["title"], params["done"])
        if task is None:
            raise ValueError("Task not found")
        return task

    if method == "PATCH" and endpoint.startswith("/tasks"):
        task_id = _resolve_task_id(endpoint, params)
        task = task_service.update_task(
            task_id,
            params.get("title"),
            params.get("done"),
        )
        if task is None:
            raise ValueError("Task not found")
        return task

    if method == "DELETE" and endpoint.startswith("/tasks"):
        task_id = _resolve_task_id(endpoint, params)
        if not task_service.delete_task(task_id):
            raise ValueError("Task not found")
        return {"message": "Task deleted"}

    raise ValueError(f"Unsupported instruction: {method} {endpoint}")