# VINUMA

VINUMA is a personal AI assistant with a Windows desktop client and an Android starter app. The desktop client is built with Python and Tkinter and includes chat, Windows speech input/output, and private local memory.

## Windows setup

1. Install Python 3 for Windows and install Ollama if you want to use the current desktop AI chat integration.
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

5. Start Ollama and download a model, for example:

   ```powershell
   ollama pull qwen2.5:0.5b
   ```

6. Start VINUMA:

   ```powershell
   py main.py
   ```

Tkinter is included with the standard Windows Python installer. If Python was installed without Tcl/Tk support, rerun the installer and add the Tcl/Tk and IDLE feature.

## Desktop configuration

- `VINUMA_OLLAMA_MODEL`: model tag (default: `qwen2.5:0.5b`).
- `VINUMA_AVATAR_FILE`: optional avatar image path.
- `VINUMA_SPEECH_RATE`: Windows speech rate from -10 to 10.

The current desktop chat integration connects to Ollama at `http://localhost:11434/v1`. It does not require a paid OpenAI API key, but it does require a compatible local model service to answer AI chat requests.

The app stores local memory in `vinuma_memory.json`. If an older `maxima_memory.json` file exists, VINUMA can still read it so saved facts are preserved; new saves go to the VINUMA-named file.

## Android and backend

- `vinuma/android/`: native Android starter using Kotlin and Jetpack Compose. See its README for setup.
- `vinuma/backend/`: authenticated FastAPI chat API. See `vinuma/README.md` for backend setup.

The desktop app and backend are separate components. The Android UI is a starter and is not yet connected to the backend.
