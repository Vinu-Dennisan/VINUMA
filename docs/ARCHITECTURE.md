# Vinuma v2 architecture

Vinuma is being developed alongside the existing Tkinter desktop application so the working app remains usable while the modular core grows.

## Implemented foundation

- `maxima_core/config.py`: environment-driven local Ollama settings and Vinuma system identity.
- `maxima_core/memory.py`: explicit, local-first user memory with atomic writes.
- `maxima_core/providers/ollama.py`: isolated Ollama HTTP adapter.
- `maxima_core/assistant.py`: conversation orchestration independent of the UI.
- `maxima_core/tasks.py`: local task/reminder persistence.
- `maxima_core/plugins.py`: plugin discovery, enable/disable settings, and permission checks.
- `maxima_core/audit.py`: append-only local audit events.
- `vinuma_plugins/`: read-only clock plugin and approval-gated local task plugin.
- `tests/`: standard-library unit tests.

## Plugin contract

Each plugin module exports a `PLUGIN` dictionary and a `run(parameters)` function. Plugins are discovered automatically, but they are not automatically enabled. Permissions are classified as `read`, `write`, `external`, or `system`. The last three require an explicit approval flag for each run. Plugin decisions are recorded locally.

## Design principles

1. Local-first by default; no cloud provider is enabled implicitly.
2. Memory is explicit: the app saves facts only when the user asks it to.
3. Keep the UI, assistant orchestration, provider, tools, and storage separate.
4. Never commit secrets, API keys, credentials, personal memory, task data, or audit logs.
5. Desktop automation and external actions must require clear user approval and leave an audit trail.
6. Run long operations away from the Tkinter UI thread.

## Run tests

    py -m unittest discover -s tests -v

The legacy `main.py` remains the desktop entry point. The new plugin/task core is currently modular and tested independently; wiring its controls into the desktop settings UI is the next milestone.
