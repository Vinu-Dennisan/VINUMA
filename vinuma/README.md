# VINUMA

VINUMA is a personal AI assistant project with a Windows desktop client, an Android starter app, and a small authenticated FastAPI backend.

## Repository layout

- `../main.py`: Windows desktop client.
- `backend/`: FastAPI chat service.
- `android/`: native Android starter (Kotlin + Jetpack Compose).

## First backend milestone

The backend currently exposes an authenticated chat API that forwards messages to an Ollama-compatible model service. It does not execute shell commands, browse files, or perform external actions. Agent capabilities will be added later behind explicit permissions and user confirmation.

## Run the backend locally

1. Install Python 3.11 or newer.
2. Run an Ollama-compatible service and make a model available to it. Ollama is one optional way to do this; the backend does not install or manage model services.
3. From this directory, install dependencies:

   ```bash
   python -m venv .venv
   # Windows PowerShell:
   .\.venv\Scripts\Activate.ps1
   # macOS/Linux:
   source .venv/bin/activate
   pip install -r backend/requirements.txt
   ```

4. Set a long, private API key and service settings.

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

5. Start the API:

   ```bash
   uvicorn backend.main:app --host 127.0.0.1 --port 8000
   ```

6. Open http://127.0.0.1:8000/docs to inspect the API.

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

## Privacy and deployment

- Do not commit real API keys, passwords, or private conversation data.
- Keep the API behind HTTPS and a private access layer when deployed.
- A cloud container does not automatically have access to a model service running on your personal PC.
- Free cloud machines may sleep or have runtime limits; they are suitable for testing, not guaranteed 24/7 availability.
- Android and web clients should call this API, not connect directly to a model service.
