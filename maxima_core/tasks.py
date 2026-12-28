"""Local task and reminder storage for Vinuma."""
from __future__ import annotations
import json
import os
import uuid
from datetime import datetime, timezone
from pathlib import Path
from threading import RLock
from typing import Any

class TaskStore:
    """Persist lightweight tasks locally; no external account is required."""
    def __init__(self, path: str | Path = "vinuma_tasks.json"):
        self.path = Path(path).expanduser()
        self._lock = RLock()

    def _read(self) -> list[dict[str, Any]]:
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
            return data if isinstance(data, list) else []
        except (FileNotFoundError, OSError, json.JSONDecodeError):
            return []

    def _write(self, items: list[dict[str, Any]]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temp = self.path.with_name(self.path.name + ".tmp")
        temp.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")
        os.replace(temp, self.path)

    def add(self, title: str, due_at: str | None = None) -> dict[str, Any]:
        title = title.strip()
        if not title:
            raise ValueError("Task title must not be empty.")
        if due_at:
            datetime.fromisoformat(due_at.replace("Z", "+00:00"))
        item = {"id": uuid.uuid4().hex[:12], "title": title,
                "due_at": due_at, "done": False,
                "created_at": datetime.now(timezone.utc).isoformat()}
        with self._lock:
            items = self._read()
            items.append(item)
            self._write(items)
        return dict(item)

    def list(self, include_done: bool = False) -> list[dict[str, Any]]:
        with self._lock:
            items = self._read()
            return [dict(x) for x in items if include_done or not x.get("done")]

    def complete(self, task_id: str) -> bool:
        with self._lock:
            items = self._read()
            for item in items:
                if item.get("id") == task_id:
                    item["done"] = True
                    item["completed_at"] = datetime.now(timezone.utc).isoformat()
                    self._write(items)
                    return True
        return False
