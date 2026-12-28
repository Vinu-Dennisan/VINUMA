# Vinuma phone + laptop app (cloud AI)

This is the first responsive, installable web app milestone. It works in modern mobile and desktop browsers and can be installed as a PWA. One app codebase serves Android, iOS home-screen installation, Windows, macOS, and Linux browsers/desktops.

## Architecture

- `cloud_app/app.py`: FastAPI backend and OpenAI-compatible cloud model adapter.
- `cloud_app/static/`: responsive chat UI, PWA manifest, and offline shell.
- Provider API keys stay on the server in `AI_API_KEY`; they are never placed in browser code.
- `VINUMA_ACCESS_TOKEN` protects chat requests. Use a long random secret and share it only with trusted devices.
- Conversation history currently lives in the active browser tab. Cross-device accounts, synced history, and durable cloud memory are not implemented yet.

## Deploy on Render

1. Create a Render account and choose **New → Blueprint** for this GitHub repository, selecting branch `vinuma-cloud-app`.
2. Review the `vinuma-cloud` web service from `render.yaml`.
3. Set `AI_API_KEY` to an API key from the cloud AI provider. Keep it private.
4. Set `VINUMA_ACCESS_TOKEN` to a long random value; do not commit either secret.
5. Deploy. Render provides an HTTPS URL.
6. Open the URL on your phone and laptop. In the browser menu choose **Install app** or **Add to Home Screen**.

The default provider is OpenAI-compatible. You can change `AI_BASE_URL`, `AI_MODEL`, and `AI_API_KEY` in the server environment to use another compatible provider.

## Local development

```bash
python -m venv .venv
# Activate the virtual environment, then:
pip install -r requirements-cloud.txt
export AI_API_KEY="your-provider-key"
export VINUMA_ACCESS_TOKEN="a-long-random-secret"
uvicorn cloud_app.app:app --reload
```

On Windows PowerShell use `$env:AI_API_KEY="..."` and `$env:VINUMA_ACCESS_TOKEN="..."`.

## Current limitations

This is an early access chat foundation, not the complete mobile/desktop product. There is no account registration, multi-user database, synced conversation history, cloud memory, push notification service, voice pipeline, native mobile package, or laptop automation bridge yet. The service token is a simple private beta gate, not a replacement for per-user authentication.
