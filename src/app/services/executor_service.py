from src.app.services import task_service


def execute_instruction(instruction: dict):
    endpoint = instruction["endpoint"]
    method = instruction["method"].upper()
    params = instruction.get("params", {})

    if method == "GET" and endpoint == "/tasks":
        return task_service.get_all_tasks()

    if method == "POST" and endpoint == "/tasks":
        return task_service.create_task(
            params["title"],
            params.get("done", False),
        )

    if method == "PUT" and endpoint.startswith("/tasks/"):
        task_id = int(endpoint.split("/")[-1]) if endpoint.count("/") > 2 else params["task_id"]
        task = task_service.replace_task(task_id, params["title"], params["done"])
        if task is None:
            raise ValueError("Task not found")
        return task

    if method == "PATCH" and endpoint.startswith("/tasks/"):
        task_id = int(endpoint.split("/")[-1]) if endpoint.count("/") > 2 else params["task_id"]
        task = task_service.update_task(
            task_id,
            params.get("title"),
            params.get("done"),
        )
        if task is None:
            raise ValueError("Task not found")
        return task

    if method == "DELETE" and endpoint.startswith("/tasks/"):
        task_id = int(endpoint.split("/")[-1]) if endpoint.count("/") > 2 else params["task_id"]
        if not task_service.delete_task(task_id):
            raise ValueError("Task not found")
        return {"message": "Task deleted"}

    raise ValueError(f"Unsupported instruction: {method} {endpoint}")
