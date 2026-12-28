"""One-time setup for Vinuma on Windows, macOS, and Linux."""
import platform
import subprocess
import sys

MIN_PYTHON = (3, 10)

def main() -> int:
    version = sys.version_info[:2]
    print(f"Vinuma setup — {platform.system()} / Python {version[0]}.{version[1]}")
    if version < MIN_PYTHON:
        print("Vinuma requires Python 3.10 or newer.")
        return 1
    try:
        import tkinter  # noqa: F401
    except ImportError:
        print("Tkinter is missing. Install the OS package for Python Tk support, then rerun setup.")
        return 1
    print("Installing desktop chat dependency…")
    subprocess.run([sys.executable, "-m", "pip", "install", "--upgrade", "openai"], check=True)
    print("\nSetup complete.")
    print("1) Install and start Ollama: https://ollama.com/")
    print("2) Download the default model: ollama pull qwen2.5:0.5b")
    print("3) Launch Vinuma: python main.py")
    print("Optional image formats (JPG/WebP/BMP): python -m pip install pillow")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
