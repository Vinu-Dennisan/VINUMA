import os
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from cloud_app.app import app


class CloudApiTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def test_health_and_pwa_files_are_public(self):
        self.assertEqual(self.client.get("/api/health").status_code, 200)
        self.assertEqual(self.client.get("/").status_code, 200)
        self.assertEqual(self.client.get("/manifest.webmanifest").status_code, 200)
        self.assertEqual(self.client.get("/sw.js").status_code, 200)

    def test_chat_requires_configured_access_token(self):
        payload = {"messages": [{"role": "user", "content": "Hello"}]}
        with patch.dict(os.environ, {}, clear=True):
            self.assertEqual(self.client.post("/api/chat", json=payload).status_code, 503)
        with patch.dict(os.environ, {"VINUMA_ACCESS_TOKEN": "correct-token"}, clear=True):
            response = self.client.post("/api/chat", json=payload,
                                        headers={"Authorization": "Bearer wrong-token"})
        self.assertEqual(response.status_code, 401)

    def test_chat_requires_provider_key_after_authentication(self):
        payload = {"messages": [{"role": "user", "content": "Hello"}]}
        with patch.dict(os.environ, {"VINUMA_ACCESS_TOKEN": "test-token"}, clear=True):
            response = self.client.post("/api/chat", json=payload,
                                        headers={"Authorization": "Bearer test-token"})
        self.assertEqual(response.status_code, 503)

    def test_chat_rejects_empty_message(self):
        payload = {"messages": [{"role": "user", "content": ""}]}
        with patch.dict(os.environ, {"VINUMA_ACCESS_TOKEN": "test-token"}, clear=True):
            response = self.client.post("/api/chat", json=payload,
                                        headers={"Authorization": "Bearer test-token"})
        self.assertEqual(response.status_code, 422)


if __name__ == "__main__":
    unittest.main()
