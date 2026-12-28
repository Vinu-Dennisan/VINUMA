"""Auto-discovered, opt-in plugins with permission checks."""
from __future__ import annotations
import importlib
import pkgutil
from pathlib import Path
from typing import Any
from .audit import AuditLog

PERMISSIONS_REQUIRING_APPROVAL = {"write", "external", "system"}

class PluginError(RuntimeError):
    pass

class PluginManager:
    """Discover plugins, keep them disabled by default, and gate risky actions."""
    def __init__(self, package: str = "vinuma_plugins",
                 settings_path: str | Path = "vinuma_plugins.json",
                 audit: AuditLog | None = None):
        self.package = package
        self.settings_path = Path(settings_path)
        self.audit = audit or AuditLog()
        self._plugins: dict[str, Any] = {}
        self._settings = self._load_settings()
        self.discover()

    def _load_settings(self) -> dict[str, bool]:
        import json
        try:
            value = json.loads(self.settings_path.read_text(encoding="utf-8"))
            return {str(k): bool(v) for k, v in value.items()} if isinstance(value, dict) else {}
        except (OSError, ValueError):
            return {}

    def _save_settings(self) -> None:
        import json, os
        self.settings_path.parent.mkdir(parents=True, exist_ok=True)
        temp = self.settings_path.with_name(self.settings_path.name + ".tmp")
        temp.write_text(json.dumps(self._settings, indent=2), encoding="utf-8")
        os.replace(temp, self.settings_path)

    def discover(self) -> list[dict[str, Any]]:
        package = importlib.import_module(self.package)
        for item in pkgutil.iter_modules(package.__path__):
            if item.name.startswith("_"):
                continue
            module = importlib.import_module(f"{self.package}.{item.name}")
            spec = getattr(module, "PLUGIN", None)
            runner = getattr(module, "run", None)
            if not isinstance(spec, dict) or not callable(runner):
                continue
            plugin_id = str(spec.get("id", item.name))
            permission = str(spec.get("permission", "external"))
            if permission not in {"read", "write", "external", "system"}:
                continue
            self._plugins[plugin_id] = module
            self._settings.setdefault(plugin_id, bool(spec.get("enabled_by_default", False)))
        self._save_settings()
        return self.list_plugins()

    def list_plugins(self) -> list[dict[str, Any]]:
        result = []
        for plugin_id, module in sorted(self._plugins.items()):
            spec = module.PLUGIN
            result.append({"id": plugin_id, "name": spec.get("name", plugin_id),
                           "description": spec.get("description", ""),
                           "permission": spec.get("permission", "external"),
                           "enabled": self._settings.get(plugin_id, False)})
        return result

    def set_enabled(self, plugin_id: str, enabled: bool) -> None:
        if plugin_id not in self._plugins:
            raise PluginError(f"Unknown plugin: {plugin_id}")
        self._settings[plugin_id] = bool(enabled)
        self._save_settings()
        self.audit.record(f"plugin:{plugin_id}", "enabled" if enabled else "disabled")

    def run(self, plugin_id: str, parameters: dict[str, Any] | None = None,
            *, approved: bool = False) -> Any:
        module = self._plugins.get(plugin_id)
        if module is None:
            raise PluginError(f"Unknown plugin: {plugin_id}")
        if not self._settings.get(plugin_id, False):
            raise PluginError(f"{plugin_id} is disabled. Enable it in Vinuma settings first.")
        permission = module.PLUGIN.get("permission", "external")
        if permission in PERMISSIONS_REQUIRING_APPROVAL and not approved:
            self.audit.record(f"plugin:{plugin_id}", "approval_required")
            raise PluginError(f"{plugin_id} needs your approval before it can run.")
        try:
            result = module.run(dict(parameters or {}))
            self.audit.record(f"plugin:{plugin_id}", "success")
            return result
        except Exception as exc:
            self.audit.record(f"plugin:{plugin_id}", "error", str(exc))
            raise
