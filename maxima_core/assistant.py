"""Provider-independent conversation orchestration."""
from .config import Settings
from .memory import LocalMemory
from .providers.ollama import OllamaProvider

class Assistant:
    def __init__(self, settings: Settings | None = None, memory: LocalMemory | None = None):
        self.settings = settings or Settings.from_env()
        self.memory = memory or LocalMemory(self.settings.memory_path)
        self.provider = OllamaProvider(
            self.settings.ollama_base_url, self.settings.ollama_model,
            self.settings.request_timeout_seconds,
        )
        self.history: list[dict[str, str]] = []

    def reset_conversation(self) -> None:
        self.history.clear()

    def reply(self, user_text: str) -> str:
        user_text = user_text.strip()
        if not user_text:
            raise ValueError("Message must not be empty.")
        system = self.settings.system_prompt
        memory_context = self.memory.as_prompt_context()
        if memory_context:
            system += "\n\nUser-approved memory (use only when relevant):\n" + memory_context
        messages = [{"role": "system", "content": system}, *self.history,
                    {"role": "user", "content": user_text}]
        answer = self.provider.chat(messages)
        self.history.extend([
            {"role": "user", "content": user_text},
            {"role": "assistant", "content": answer},
        ])
        return answer
