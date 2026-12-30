# VINUMA

VINUMA is a personal AI assistant with a hybrid ChatGPT + JARVIS experience:
a practical chat interface, a voice-first mode, personal memory, and carefully
permissioned agent tools.

## Repository layout

- `backend/`: FastAPI service that connects the clients to an Ollama model.
- `android/`: reserved for the native Android client (Kotlin + Jetpack Compose).
- The existing repository files are left untouched.

## First milestone

This milestone provides a small authenticated chat API. It deliberately does
not execute shell commands, browse files, or perform external actions. Those
agent capabilities will be added later behind explicit permissions and user
confirmation.

## Run the backend locally

1. Install Python 3.11 or newer.
2. Install and start Ollama: https://ollama.com/
3. Pull a small model, for example:

   ```bash
   ollama pull qwen2.5:0.5b
   ```

4. From this directory, install dependencies:

   ```bash
   python -m venv .venv
   # Windows PowerShell:
   .\.venv\Scripts\Activate.ps1
   # macOS/Linux:
   source .venv/bin/activate
   pip install -r backend/requirements.txt
   ```

5. Set a long, private API key and model settings.

   Windows PowerShell:
   ```powershell
   $env:VINUMA_API_KEY = "replace-with-a-long-random-secret"
   $env:OLLAMA_BASE_URL = "http://127.0.0.1:11434"
   $env:VINUMA_MODEL = "qwen2.5:0.5b"
   ```

   macOS/Linux:
   ```bash
   export VINUMA_API_KEY="replace-with-a-long-random-secret"
   export OLLAMA_BASE_URL="http://127.0.0.1:11434"
   export VINUMA_MODEL="qwen2.5:0.5b"
   ```

6. Start the API:

   ```bash
   uvicorn backend.main:app --host 127.0.0.1 --port 8000
   ```

7. Open http://127.0.0.1:8000/docs to inspect the API.

## API

- `GET /health`: service health (no model details or secrets).
- `POST /api/chat`: authenticated chat request.

Send an `Authorization: Bearer <VINUMA_API_KEY>` header to `POST /api/chat`.

Example body:

```json
{
  "messages": [
    {"role": "user", "content": "Hello, VINUMA!"}
  ]
}
```

## Deployment and privacy notes

- Do not commit real API keys, passwords, or private conversation data.
- Keep the API behind HTTPS and a private access layer when deployed.
- Set `OLLAMA_BASE_URL` to a reachable Ollama service. A cloud container does
  not automatically have access to Ollama running on your personal PC.
- Free cloud machines may sleep or have runtime limits; they are suitable for
  testing, not guaranteed 24/7 availability.
- Android and web clients should call this API, not connect directly to Ollama.
