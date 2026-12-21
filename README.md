# Maxima

Maxima is a Windows desktop chat assistant built with Python and Tkinter. It
uses a local Ollama server as its primary AI provider. Chat prompts are sent to
the Ollama service running on your computer.

## Windows 11 setup

1. Install Python 3 for Windows and Ollama. During Python setup, enable the
   option to add Python to `PATH`.
2. Open PowerShell in this project folder.
3. Create and activate a virtual environment:

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

   If PowerShell blocks activation, you can run the app with
   `.\.venv\Scripts\python.exe` instead of changing the system execution
   policy.
4. Install the Python client used by Maxima:

   ```powershell
   py -m pip install openai
   ```

5. Download the default model and make sure Ollama is running:

   ```powershell
   ollama pull qwen2.5:0.5b
   ```

6. Start Maxima:

   ```powershell
   py main.py
   ```

Tkinter is included with the standard Windows Python installer. If Python was
installed without Tcl/Tk support, rerun the Python installer and add the
Tcl/Tk and IDLE feature.

## Choosing the Ollama model

Maxima uses `qwen2.5:0.5b` by default. To use another model, first download it
with Ollama, then set `MAXIMA_OLLAMA_MODEL` in PowerShell before starting
Maxima. For example:

```powershell
ollama pull qwen2.5:1.5b
$env:MAXIMA_OLLAMA_MODEL = "qwen2.5:1.5b"
py main.py
```

That setting applies to the current PowerShell window. To make it persistent
for your Windows account, use `setx MAXIMA_OLLAMA_MODEL "qwen2.5:1.5b"`, then
open a new PowerShell window. Choose a model that fits your available memory;
larger models use more RAM and disk space.

## Troubleshooting

- **Cannot connect to Ollama:** Open or start the Ollama application, then
  retry. Maxima connects to `http://localhost:11434`.
- **Model not found:** Pull the configured model with
  `ollama pull <model-name>`. The configured name must match the Ollama model
  tag exactly.
- **Ollama is slow or times out:** Confirm the model is available and close
  memory-heavy applications. Smaller models are generally a better fit for
  computers with 8 GB RAM.

Maxima currently uses Ollama only; no cloud AI provider is configured.

## Avatar and persona

Maxima has a warm, romantic-friendly companion personality and a built-in
illustrated avatar. You can choose a photo or image from **Settings**.
Supported native Tkinter formats are PNG and GIF. JPG, JPEG, BMP, and WebP
images are also supported when the optional Pillow package is installed:

```powershell
py -m pip install pillow
```

The selected avatar path is saved in `maxima_memory.json`. You can also set
an avatar for the current session with an environment variable:

```powershell
$env:MAXIMA_AVATAR_FILE="C:\Users\YourName\Pictures\maxima.png"
py main.py
```
