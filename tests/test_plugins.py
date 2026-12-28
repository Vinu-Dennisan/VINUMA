import tempfile
import unittest
from pathlib import Path
from maxima_core.plugins import PluginManager, PluginError

class PluginManagerTests(unittest.TestCase):
    def test_safe_plugin_discovery_and_enable_switch(self):
        with tempfile.TemporaryDirectory() as directory:
            manager = PluginManager(settings_path=Path(directory) / "plugins.json")
            self.assertIn("clock", [x["id"] for x in manager.list_plugins()])
            manager.set_enabled("clock", True)
            self.assertIn(" at ", manager.run("clock"))

    def test_write_plugin_requires_approval(self):
        with tempfile.TemporaryDirectory() as directory:
            manager = PluginManager(settings_path=Path(directory) / "plugins.json")
            manager.set_enabled("tasks", True)
            with self.assertRaises(PluginError):
                manager.run("tasks", {"action": "add", "title": "Test"})
            result = manager.run("tasks", {"action": "add", "title": "Test",
                                           "storage_path": str(Path(directory) / "tasks.json")},
                                 approved=True)
            self.assertIn("Added task", result)

if __name__ == "__main__":
    unittest.main()
