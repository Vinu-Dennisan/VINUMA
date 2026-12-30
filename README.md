# VINUMA

VINUMA is a personal AI assistant with a Windows desktop client and an Android starter app. The desktop client is built with Python and Tkinter and includes chat, Windows speech input/output, and private local memory.

## Windows setup

1. Install Python 3 for Windows.
2. Open PowerShell in this project folder.
3. Create and activate a virtual environment:

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

4. Install the desktop client's Python dependency:

   ```powershell
   py -m pip install openai
   ```

5. Configure an OpenAI-compatible local model endpoint if you want AI chat. The desktop client reads `VINUMA_MODEL` and `VINUMA_BASE_URL`; no provider is bundled or started automatically. The default endpoint is the local Ollama-compatible endpoint at `http://127.0.0.1:11434/v1`, so configure a compatible service before using model chat. You do not need an OpenAI API key when using a local compatible endpoint.

6. Start VINUMA:

   ```powershell
   py main.py
   ```

Tkinter is included with the standard Windows Python installer. If Python was installed without Tcl/Tk support, rerun the installer and add the Tcl/Tk and IDLE feature.

## Configuration

- `VINUMA_MODEL`: model identifier sent to the configured endpoint.
- `VINUMA_BASE_URL`: OpenAI-compatible API base URL.
- `VINUMA_API_KEY`: optional provider key if the chosen endpoint requires one.
- `VINUMA_AVATAR_FILE`: optional avatar image path.
- `VINUMA_SPEECH_RATE`: Windows speech rate from -10 to 10.

The app's local memory is stored in `vinuma_memory.json`. If an older `maxima_memory.json` file exists, VINUMA can still read it; new saves go to the VINUMA-named file, preserving existing saved facts.

## Android

The Android starter project is in `vinuma/android`. See its README for Android Studio setup. The mobile UI is branded VINUMA; backend integration and real voice input/output are future milestones.

## Backend

The FastAPI backend is in `vinuma/backend`. Its current chat route still expects an Ollama-compatible service; see `vinuma/README.md` for its setup. The desktop app and backend are separate clients/components.

## Avatar and persona

You can choose an avatar from **Settings**. Native Tkinter supports PNG and GIF. JPG, JPEG, BMP, and WebP are supported when Pillow is installed:

```powershell
py -m pip install pillow
```
