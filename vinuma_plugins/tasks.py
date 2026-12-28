"""Local task-list plugin; writes require explicit approval."""
from maxima_core.tasks import TaskStore
PLUGIN = {"id": "tasks", "name": "Tasks and reminders",
          "description": "Create, list, and complete tasks stored on this computer.",
          "permission": "write", "enabled_by_default": True}
def run(parameters: dict) -> str:
    store = TaskStore(parameters.get("storage_path", "vinuma_tasks.json"))
    action = parameters.get("action", "list")
    if action == "add":
        item = store.add(str(parameters.get("title", "")), parameters.get("due_at"))
        return f"Added task {item['id']}: {item['title']}"
    if action == "complete":
        task_id = str(parameters.get("task_id", ""))
        return "Task completed." if store.complete(task_id) else "I couldn't find that task."
    if action == "list":
        items = store.list(bool(parameters.get("include_done", False)))
        return "\n".join(f"{x['id']} · {x['title']}" for x in items) or "You have no pending tasks."
    raise ValueError("Action must be add, list, or complete.")
