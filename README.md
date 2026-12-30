# Vinuma — Personal AI Assistant

Vinuma is a cloud-hosted personal AI assistant designed to work from your phone and laptop through an installable Progressive Web App (PWA). This repository's active app is cloud-only: it does not require Ollama, local model downloads, or a desktop Python installation.

## Desktop app — Windows 10 and Windows 11 first

Vinuma Desktop uses a lightweight Tauri shell around the existing web interface. AI, memory, reminders and research still require a configured Vinuma cloud API; no local model or Ollama installation is used.

### Download the Windows installer

1. Open the repository's **Actions** tab on the `vinuma-desktop-cross-platform` branch.
2. Open **Vinuma Windows Desktop build** and wait for the Windows job to pass.
3. Open the completed workflow run and download **vinuma-windows-installers** from Artifacts.
4. Extract the artifact ZIP and run the `.exe` or `.msi` installer.
5. Open Vinuma Settings and enter your deployed HTTPS Vinuma cloud server URL and private access token.

The Windows installer is unsigned in this first build, so Windows SmartScreen may show a warning. Only install builds downloaded from this repository's Actions page. The cloud API must be deployed separately before AI features can connect.

### Build locally on Windows

Install Python 3.11, Node.js 22 and Rust stable, then run these commands in PowerShell from the repository folder:

```powershell
python scripts/generate-icons.py
npm install
npm run tauri -- build
```

## Run the cloud API locally

Requires Python 3.10 or newer.

```powershell
python -m venv .venv
.venv\\Scripts\\Activate.ps1
python -m pip install -r requirements-cloud.txt
```

Set the following environment variables before starting the server:

- `AI_API_KEY`: API key for your chosen OpenAI-compatible provider.
- `AI_BASE_URL`: provider API base URL (defaults to OpenAI).
- `AI_MODEL`: model name (defaults to `gpt-4o-mini`).
- `VINUMA_ACCESS_TOKEN`: private access token required by the chat API.

Start the app:

```powershell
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
