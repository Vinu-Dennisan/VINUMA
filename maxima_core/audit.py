"""Append-only local audit log for tool and plugin actions."""
import json
from datetime import datetime, timezone
from pathlib import Path
from threading import RLock

class AuditLog:
    def __init__(self, path: str | Path = "vinuma_audit.jsonl"):
        self.path = Path(path).expanduser()
        self._lock = RLock()

    def record(self, action: str, status: str, detail: str = "") -> None:
        event = {"timestamp": datetime.now(timezone.utc).isoformat(),
                 "action": action, "status": status, "detail": detail[:500]}
        with self._lock:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with self.path.open("a", encoding="utf-8") as handle:
                handle.write(json.dumps(event, ensure_ascii=False) + "\n")
