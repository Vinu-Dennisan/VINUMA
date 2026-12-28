"""Explicit, local-first memory storage for Maxima."""
import json
import os
from pathlib import Path
from threading import RLock
from typing import Any

class LocalMemory:
    """Store user-approved facts and notes; never save information automatically."""
    def __init__(self, path: str | Path):
        self.path = Path(path).expanduser()
        self._lock = RLock()
        self._data: dict[str, Any] = {"facts": {}, "notes": []}
        self.load()

    def load(self) -> dict[str, Any]:
        with self._lock:
            try:
                loaded = json.loads(self.path.read_text(encoding="utf-8"))
                if isinstance(loaded, dict):
                    facts, notes = loaded.get("facts", {}), loaded.get("notes", [])
                    self._data = {
                        "facts": facts if isinstance(facts, dict) else {},
                        "notes": notes if isinstance(notes, list) else [],
                    }
            except FileNotFoundError:
                self._data = {"facts": {}, "notes": []}
            except (OSError, json.JSONDecodeError):
                self._data = {"facts": {}, "notes": []}
            return self.snapshot()

    def snapshot(self) -> dict[str, Any]:
        with self._lock:
            return json.loads(json.dumps(self._data, ensure_ascii=False))

    def remember_fact(self, key: str, value: str) -> None:
        key, value = key.strip(), value.strip()
        if not key or not value:
            raise ValueError("Fact key and value must not be empty.")
        with self._lock:
            self._data["facts"][key] = value
            self._save()

    def add_note(self, note: str) -> None:
        note = note.strip()
        if not note:
            raise ValueError("Note must not be empty.")
        with self._lock:
            self._data["notes"].append(note)
            self._save()

    def clear(self) -> None:
        with self._lock:
            self._data = {"facts": {}, "notes": []}
            self._save()

    def _save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temporary = self.path.with_name(self.path.name + ".tmp")
        temporary.write_text(json.dumps(self._data, ensure_ascii=False, indent=2), encoding="utf-8")
        os.replace(temporary, self.path)

    def as_prompt_context(self) -> str:
        data = self.snapshot()
        lines = [f"- {key}: {value}" for key, value in data["facts"].items()]
        lines.extend(f"- {note}" for note in data["notes"])
        return "\n".join(lines)
