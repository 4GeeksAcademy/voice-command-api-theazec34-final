tasks: list[dict] = []
_next_id = 1  
def get_all_tasks() -> list[dict]:
    return tasks
def create_task(title: str, done: bool = False) -> dict:
    global _next_id
    task = {"id": _next_id, "title": title, "done": done}
    _next_id += 1
    tasks.append(task)
    return task
def get_task_by_id(task_id: int) -> dict | None:
    for task in tasks:
        if task["id"] == task_id:
            return task
    return None
def replace_task(task_id: int, title: str, done: bool) -> dict | None:
    task = get_task_by_id(task_id)
    if task is None:
        return None
    task["title"] = title
    task["done"] = done
    return task
def update_task(task_id: int, title: str | None = None, done: bool | None = None) -> dict | None:
    task = get_task_by_id(task_id)
    if task is None:
        return None
    if title is not None:
        task["title"] = title
    if done is not None:
        task["done"] = done
    return task
def delete_task(task_id: int) -> bool:
    global tasks
    for i, task in enumerate(tasks):
        if task["id"] == task_id:
            tasks.pop(i)
            return True
    return False
