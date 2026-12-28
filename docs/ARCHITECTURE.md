# Maxima v2 architecture

Maxima v2 is being developed alongside the existing Tkinter application so the
current app remains usable while the new core is built.

## First milestone

- maxima_core/config.py: environment-driven runtime settings.
- maxima_core/memory.py: explicit, local-first user memory with atomic writes.
- maxima_core/providers/ollama.py: isolated Ollama HTTP adapter.
- maxima_core/assistant.py: conversation orchestration independent of the UI.
- tests/: standard-library unit tests.

## Design principles

1. Local-first by default; no cloud provider is enabled implicitly.
2. Memory is explicit: the app saves facts only when the user asks it to.
3. Keep the UI, assistant orchestration, provider, and storage separate.
4. Never commit .env, personal memory files, API keys, or credentials.
5. Add tools and autonomous actions only behind clear user approval and auditability.

## Run the foundation tests

    py -m unittest discover -s tests -v

The existing main.py remains the current entry point during this foundation
phase. The next milestone is a new interface that uses maxima_core.Assistant.
