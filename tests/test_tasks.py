import tempfile
import unittest
from pathlib import Path
from maxima_core.tasks import TaskStore

class TaskStoreTests(unittest.TestCase):
    def test_add_list_complete(self):
        with tempfile.TemporaryDirectory() as directory:
            store = TaskStore(Path(directory) / "tasks.json")
            item = store.add("Prepare project plan")
            self.assertEqual(store.list()[0]["id"], item["id"])
            self.assertTrue(store.complete(item["id"]))
            self.assertEqual(store.list(), [])
            self.assertEqual(len(store.list(include_done=True)), 1)

    def test_rejects_empty_title(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(ValueError):
                TaskStore(Path(directory) / "tasks.json").add(" ")

if __name__ == "__main__":
    unittest.main()
