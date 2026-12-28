import json
import tempfile
import unittest
from pathlib import Path
from maxima_core.memory import LocalMemory

class LocalMemoryTests(unittest.TestCase):
    def test_facts_and_notes_persist(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "memory.json"
            memory = LocalMemory(path)
            memory.remember_fact("preferred_name", "Vinu")
            memory.add_note("Working on Maxima v2")
            loaded = LocalMemory(path)
            self.assertEqual(loaded.snapshot(), {
                "facts": {"preferred_name": "Vinu"},
                "notes": ["Working on Maxima v2"],
            })

    def test_clear_removes_saved_memory(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "memory.json"
            memory = LocalMemory(path)
            memory.remember_fact("theme", "dark")
            memory.clear()
            self.assertEqual(json.loads(path.read_text()), {"facts": {}, "notes": []})

    def test_empty_fact_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            memory = LocalMemory(Path(directory) / "memory.json")
            with self.assertRaises(ValueError):
                memory.remember_fact("", "value")

if __name__ == "__main__":
    unittest.main()
