import os
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from unittest.mock import patch

from fastapi.testclient import TestClient
from cloud_app.app import app


class CloudApiTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.env = patch.dict(os.environ, {
            "VINUMA_ACCESS_TOKEN": "test-token",
            "VINUMA_DB_PATH": os.path.join(self.temp.name, "test.sqlite3"),
        }, clear=True)
        self.env.start()
        self.client = TestClient(app)
        self.headers = {"Authorization": "Bearer test-token"}

    def tearDown(self):
        self.env.stop()
        self.temp.cleanup()

    def test_health_and_pwa_files_are_public(self):
        self.assertEqual(self.client.get("/api/health").status_code, 200)
        self.assertEqual(self.client.get("/").status_code, 200)
        self.assertEqual(self.client.get("/manifest.webmanifest").status_code, 200)
        self.assertEqual(self.client.get("/sw.js").status_code, 200)

    def test_desktop_origin_cors_preflight_is_allowed(self):
        response = self.client.options(
            "/api/chat",
            headers={
                "Origin": "tauri://localhost",
                "Access-Control-Request-Method": "POST",
                "Access-Control-Request-Headers": "authorization,content-type",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.headers.get("access-control-allow-origin"), "tauri://localhost")
        self.assertIn("authorization", response.headers.get("access-control-allow-headers", "").lower())

    def test_untrusted_origin_is_not_allowed_by_cors(self):
        response = self.client.options(
            "/api/chat",
            headers={
                "Origin": "https://attacker.example",
                "Access-Control-Request-Method": "POST",
                "Access-Control-Request-Headers": "authorization,content-type",
            },
        )
        self.assertNotIn("access-control-allow-origin", response.headers)

    def test_chat_requires_configured_access_token(self):
        payload = {"messages": [{"role": "user", "content": "Hello"}]}
        with patch.dict(os.environ, {}, clear=True):
            self.assertEqual(self.client.post("/api/chat", json=payload).status_code, 503)
        response = self.client.post("/api/chat", json=payload,
                                    headers={"Authorization": "Bearer wrong-token"})
        self.assertEqual(response.status_code, 401)

    def test_chat_requires_provider_key_after_authentication(self):
        payload = {"messages": [{"role": "user", "content": "Hello"}]}
        response = self.client.post("/api/chat", json=payload, headers=self.headers)
        self.assertEqual(response.status_code, 503)

    def test_chat_rejects_empty_message(self):
        payload = {"messages": [{"role": "user", "content": ""}]}
        response = self.client.post("/api/chat", json=payload, headers=self.headers)
        self.assertEqual(response.status_code, 422)

    def test_memory_create_list_and_delete(self):
        saved = self.client.post("/api/memories", json={"content": "I prefer concise answers."}, headers=self.headers)
        self.assertEqual(saved.status_code, 200)
        memory_id = saved.json()["id"]
        listed = self.client.get("/api/memories", headers=self.headers)
        self.assertEqual(listed.json()["memories"][0]["content"], "I prefer concise answers.")
        deleted = self.client.delete(f"/api/memories/{memory_id}", headers=self.headers)
        self.assertEqual(deleted.status_code, 200)
        self.assertEqual(self.client.get("/api/memories", headers=self.headers).json()["memories"], [])

    def test_reminder_create_list_and_delete(self):
        due = (datetime.now(timezone.utc) + timedelta(days=1)).isoformat()
        saved = self.client.post("/api/reminders", json={"title": "Study maths", "due_at": due}, headers=self.headers)
        self.assertEqual(saved.status_code, 200)
        reminder_id = saved.json()["id"]
        self.assertEqual(self.client.get("/api/reminders", headers=self.headers).json()["reminders"][0]["title"], "Study maths")
        self.assertEqual(self.client.delete(f"/api/reminders/{reminder_id}", headers=self.headers).status_code, 200)

    def test_reminder_rejects_past_time(self):
        due = (datetime.now(timezone.utc) - timedelta(minutes=1)).isoformat()
        response = self.client.post("/api/reminders", json={"title": "Past", "due_at": due}, headers=self.headers)
        self.assertEqual(response.status_code, 422)

    def test_research_reports_missing_provider_key(self):
        response = self.client.post("/api/research", json={"query": "latest AI news"}, headers=self.headers)
        self.assertEqual(response.status_code, 503)


if __name__ == "__main__":
    unittest.main()
