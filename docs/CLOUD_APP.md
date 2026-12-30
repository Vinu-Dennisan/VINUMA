# Vinuma all-in-one cloud app

Vinuma is a cloud-only personal AI web app for phones and laptops. It does not use Ollama or local AI model downloads.

## Implemented in this milestone

- **AI chat:** OpenAI-compatible cloud model provider. Provider credentials remain server-side.
- **Personal memory:** users explicitly save and delete notes; saved notes are included as context in future chat requests.
- **Reminders:** reminders are stored in SQLite and displayed in the app. Browser notifications are checked while the app is open and notification permission is granted.
- **Voice:** browser-native speech recognition and speech synthesis, when supported by the browser.
- **Study and coding:** selectable tutor and coding-partner response modes.
- **Web research:** optional Tavily web search integration, returning source links.
- **Device actions:** share/copy latest answer using browser APIs with a user gesture. This is not unrestricted computer control.

## Important limitations

- Access is currently protected by one shared beta access token, not individual user accounts. Do not share the token publicly.
- Memory and reminders are scoped to the hash of that access token and stored in SQLite. Configure a persistent disk at `/var/data` on Render and set `VINUMA_DB_PATH=/var/data/vinuma.sqlite3`; otherwise filesystem data may be lost on redeploy.
- Reminder notifications currently require Vinuma to remain open in a browser tab and browser notifications to be enabled. Push delivery while the app is closed is not included yet.
- Speech recognition varies by browser, operating system, and language. Voice audio is handled by the browser speech engine, not a dedicated cloud voice service.
- Browser automation is permission-limited. Vinuma cannot silently execute arbitrary commands, inspect private device data, or control every app.
- Web research requires a Tavily API key configured as `TAVILY_API_KEY`. If absent, chat still works but research returns a configuration message.
- Cross-device chat synchronization, account registration, encrypted memory storage, push notifications, and native APK/EXE packages are future milestones.

## Environment variables

- `AI_API_KEY` — cloud model provider API key (required for chat).
- `AI_BASE_URL` — OpenAI-compatible API base URL (default `https://api.openai.com/v1`).
- `AI_MODEL` — model name (default `gpt-4o-mini`).
- `VINUMA_ACCESS_TOKEN` — private beta access token (required).
- `VINUMA_DB_PATH` — SQLite database path (default local `data/vinuma.sqlite3`; Render disk path recommended).
- `TAVILY_API_KEY` — optional web research key.

## Deploy on Render

1. Create a Render Blueprint from this repository and select branch `vinuma-all-in-one-cloud`.
2. Review the service and persistent disk costs before approving deployment.
3. Set `AI_API_KEY` and optionally `TAVILY_API_KEY` in Render Environment settings. Never commit secrets.
4. Render generates `VINUMA_ACCESS_TOKEN`.
5. Deploy and open the HTTPS URL.
6. Install on Android through Chrome's Install app/Add to Home screen; on iPhone through Safari Share/Add to Home Screen; on desktop through Chrome/Edge Install.

## Local development

```bash
python -m venv .venv
# Activate the environment, then:
pip install -r requirements-cloud.txt
# Set AI_API_KEY and VINUMA_ACCESS_TOKEN in your environment.
uvicorn cloud_app.app:app --reload
```


## Desktop app connection

The Tauri desktop client calls this API from a platform-specific local WebView origin. CORS is restricted to the Tauri origins (`tauri://localhost` and `http(s)://tauri.localhost`). The desktop client requires the HTTPS API URL and the same private access token configured on the server.
