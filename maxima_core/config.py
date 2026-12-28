"""Runtime configuration for Maxima v2."""
from dataclasses import dataclass
import os

@dataclass(frozen=True)
class Settings:
    ollama_base_url: str = "http://127.0.0.1:11434"
    ollama_model: str = "qwen2.5:0.5b"
    request_timeout_seconds: float = 90.0
    memory_path: str = "maxima_memory.json"
    system_prompt: str = (
        "You are Maxima, a helpful, warm, honest personal AI assistant. "
        "Be clear, practical, respectful, and protect the user's privacy."
    )

    @classmethod
    def from_env(cls) -> "Settings":
        try:
            timeout_value = max(1.0, float(os.getenv("MAXIMA_REQUEST_TIMEOUT", "90")))
        except ValueError:
            timeout_value = 90.0
        return cls(
            ollama_base_url=os.getenv("MAXIMA_OLLAMA_URL", cls.ollama_base_url).rstrip("/"),
            ollama_model=os.getenv("MAXIMA_OLLAMA_MODEL", cls.ollama_model).strip() or cls.ollama_model,
            request_timeout_seconds=timeout_value,
            memory_path=os.getenv("MAXIMA_MEMORY_PATH", cls.memory_path),
        )
