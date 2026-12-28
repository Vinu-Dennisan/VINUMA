"""Ollama chat adapter using Python standard-library HTTP."""
import json
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

class OllamaError(RuntimeError):
    """Raised when Ollama cannot complete a chat request."""

class OllamaProvider:
    def __init__(self, base_url: str, model: str, timeout: float = 90.0):
        self.base_url, self.model, self.timeout = base_url.rstrip("/"), model, timeout

    def chat(self, messages: list[dict[str, str]]) -> str:
        body = json.dumps({"model": self.model, "messages": messages, "stream": False}).encode("utf-8")
        request = Request(
            self.base_url + "/api/chat", data=body,
            headers={"Content-Type": "application/json"}, method="POST",
        )
        try:
            with urlopen(request, timeout=self.timeout) as response:
                payload = json.loads(response.read().decode("utf-8"))
        except HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")[:500]
            raise OllamaError(f"Ollama returned HTTP {exc.code}: {detail}") from exc
        except (URLError, TimeoutError, OSError) as exc:
            raise OllamaError("Cannot reach Ollama. Check that it is running and the model is installed.") from exc
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise OllamaError("Ollama returned an invalid response.") from exc
        message = payload.get("message", {})
        content = message.get("content") if isinstance(message, dict) else None
        if not isinstance(content, str) or not content.strip():
            raise OllamaError("Ollama returned an empty assistant response.")
        return content.strip()
