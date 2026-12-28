# Vinuma — Personal AI Assistant

Vinuma is a Windows desktop personal AI assistant built with Python and Tkinter. The current desktop app uses a local Ollama server, so conversations stay on your computer unless you deliberately add an external provider or integration.

## Windows 11 setup

1. Install Python 3 for Windows and [Ollama](https://ollama.com/). During Python setup, enable **Add Python to PATH**.
2. Open PowerShell in this project folder.
3. Create and activate a virtual environment:

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

   If PowerShell blocks activation, run commands with `.\.venv\Scripts\python.exe`.
4. Install the current desktop app dependency:

   ```powershell
   py -m pip install openai
   ```

5. Download the default local model and make sure Ollama is running:

   ```powershell
   ollama pull qwen2.5:0.5b
   ```

6. Launch Vinuma:

   ```powershell
   py main.py
   ```

Tkinter is included with the standard Windows Python installer. If it is missing, rerun the installer and add Tcl/Tk and IDLE.

## Configuration

Vinuma uses `qwen2.5:0.5b` by default. To use another Ollama model:

```powershell
ollama pull qwen2.5:1.5b
$env:VINUMA_OLLAMA_MODEL = "qwen2.5:1.5b"
py main.py
```

Core v2 settings also support `VINUMA_OLLAMA_URL`, `VINUMA_REQUEST_TIMEOUT`, and `VINUMA_MEMORY_PATH`. The legacy desktop memory file name `maxima_memory.json` is retained so existing saved preferences are not lost.

## Vinuma v2 foundation

The modular core is being built alongside the existing desktop UI:

- `maxima_core/`: configuration, local memory, Ollama provider, tasks, plugin manager, and audit log.
- `vinuma_plugins/`: built-in read-only clock and local task plugins.
- `tests/`: standard-library unit tests.

### Plugins and permissions

Plugins are discovered from `vinuma_plugins/` and can be switched on or off in the plugin manager. New plugins are disabled by default unless explicitly marked otherwise. Plugins that write local data or perform external/system actions require an explicit approval flag at execution time. Every plugin execution decision is recorded in `vinuma_audit.jsonl`.

### Tasks and reminders

The local task store supports adding, listing, and completing tasks. Optional due dates use ISO 8601 timestamps. This first milestone stores reminders; background notifications and calendar integrations are future work.

Run the tests from the project folder:

```powershell
py -m unittest discover -s tests -v
```

## Privacy and safety

- Local-first by default; no cloud provider is enabled implicitly.
- Memory and tasks are stored locally.
- Do not commit API keys, credentials, personal memory, task data, or audit logs.
- Desktop automation, messaging, and external integrations will be added behind visible permissions and user confirmation.

## Avatar

The desktop app includes an illustrated avatar and lets you choose a photo in Settings. PNG and GIF work with Tkinter. JPG, JPEG, BMP, and WebP require optional Pillow:

```powershell
py -m pip install pillow
```


## Phone + laptop cloud app (early access)

A responsive, installable Vinuma PWA and cloud AI API are available on the `vinuma-cloud-app` branch.

- Read [cloud app setup and deployment](docs/CLOUD_APP.md).
- Deploy with the included `render.yaml` blueprint.
- Provider keys remain on the server; configure `AI_API_KEY` and `VINUMA_ACCESS_TOKEN` as deployment secrets.
- The first milestone supports chat from mobile and desktop browsers. Account sign-in, cross-device conversation sync, voice, notifications, and native apps are future milestones.

