# Vinuma — Personal AI Assistant

Vinuma is a cloud-hosted personal AI assistant designed to work from your phone and laptop through an installable Progressive Web App (PWA). This repository's active app is cloud-only: it does not require Ollama, local model downloads, or a desktop Python installation.

## Desktop app (Windows, macOS and Linux)

Vinuma Desktop uses a lightweight Tauri shell around the existing web interface. AI, memory, reminders and research still require a configured Vinuma cloud API; no local model or Ollama installation is used.

### Build installers

1. Open the repository's **Actions** tab on the `vinuma-desktop-cross-platform` branch.
2. Open the **Vinuma Desktop builds** workflow and wait for all three platform jobs to finish.
3. Download the matching artifact: Windows installers (`.msi` / `.exe`), macOS disk image (`.dmg`), or Linux packages (`.deb` / `.AppImage`).
4. Install and open Vinuma. In **Settings**, enter the HTTPS URL of your Vinuma cloud server and its private access token.

For local development, install Python 3.11, Node.js 22, Rust stable, and the platform's Tauri prerequisites, then run:

```bash
python scripts/generate-icons.py
npm install
npm run tauri -- dev
```

To build locally, run `npm run tauri -- build`.

## Run the cloud API locally

Requires Python 3.10 or newer.

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements-cloud.txt
```

Set the following environment variables before starting the server:

- `AI_API_KEY`: API key for your chosen OpenAI-compatible provider.
- `AI_BASE_URL`: provider API base URL (defaults to OpenAI).
- `AI_MODEL`: model name (defaults to `gpt-4o-mini`).
- `VINUMA_ACCESS_TOKEN`: private access token required by the chat API.

Start the app:

```bash
uvicorn cloud_app.app:app --host 127.0.0.1 --port 8000
```

Open `http://127.0.0.1:8000`.

## Deploy

The included `render.yaml` is a Render Blueprint for the cloud service.

1. Connect this GitHub repository to Render and select the cloud-app branch (or deploy after its pull request is merged).
2. Add `AI_API_KEY` in Render's Environment settings. Never commit or share this secret.
3. Render generates `VINUMA_ACCESS_TOKEN` from the Blueprint.
4. Deploy and open the HTTPS URL provided by Render.

Review the selected Render plan and its current price before creating the service.

## Install on devices

After deployment to HTTPS:

- **Android:** Open Vinuma in Chrome, then choose **Install app** or **Add to Home screen**.
- **iPhone:** Open Vinuma in Safari, tap **Share**, then **Add to Home Screen**.
- **Windows/macOS laptop:** Open Vinuma in Chrome or Edge and use the install icon in the address bar or the browser menu.

## Current scope

The first cloud milestone provides responsive chat and an installable PWA shell. User accounts, synchronized chat history across devices, persistent cloud memory, voice, notifications, and native app packages are not yet implemented.

See [Cloud app setup and deployment](docs/CLOUD_APP.md) for additional details.
