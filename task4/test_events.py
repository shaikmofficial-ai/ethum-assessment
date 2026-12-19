import unittest
from unittest.mock import patch
from tempfile import TemporaryDirectory
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

from fastapi.testclient import TestClient

import database
from main import app
from worker import process_next_event


class TestEvents(unittest.TestCase):

    def setUp(self):

        self.temp_dir = TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        db_path = Path(self.temp_dir.name) / "test.db"

        patcher = patch("database.DB_PATH", db_path)
        patcher.start()
        self.addCleanup(patcher.stop)

        database.init_db()

        self.client = TestClient(app)
        self.addCleanup(self.client.close)

        self.event = {
            "id": "evt_test",
            "type": "lead.created",
            "payload": {"name": "Shaik Abdulla"}
        }

    def test_idempotency(self):

        first = self.client.post("/events", json=self.event)
        second = self.client.post("/events", json=self.event)

        self.assertEqual(first.status_code, 202)
        self.assertEqual(second.status_code, 200)

        self.assertFalse(first.json()["duplicate"])
        self.assertTrue(second.json()["duplicate"])

        self.assertEqual(database.get_stats()["pending"], 1)

    def test_concurrent_idempotency(self):

        def send_request(_):
            client = TestClient(app)

            try:
                return client.post(
                    "/events", json=self.event
                ).status_code

            finally:
                client.close()

        with ThreadPoolExecutor(max_workers=5) as executor:
            results = list(executor.map(send_request, range(5)))

        self.assertEqual(results.count(202), 1)
        self.assertEqual(results.count(200), 4)
        self.assertEqual(database.get_stats()["pending"], 1)

    def test_invalid_event(self):

        response = self.client.post(
            "/events",
            json={"id": "evt_invalid"}
        )

        self.assertEqual(response.status_code, 422)

    def test_event_not_found(self):

        response = self.client.get("/events/unknown")

        self.assertEqual(response.status_code, 404)

    @patch("worker.requests.post")
    def test_successful_delivery(self, mock_post):

        mock_post.return_value.status_code = 200

        self.client.post("/events", json=self.event)

        process_next_event()

        event = database.get_event("evt_test")

        self.assertEqual(event["status"], "delivered")
        self.assertEqual(event["attempts"], 1)

    @patch("worker.requests.post")
    def test_retry_then_success(self, mock_post):

        self.client.post("/events", json=self.event)

        with patch("worker.time.time", return_value=1000) as clock:

            mock_post.return_value.status_code = 503

            process_next_event()

            event = database.get_event("evt_test")

            self.assertEqual(event["status"], "pending")
            self.assertEqual(event["attempts"], 1)
            self.assertEqual(event["last_error"], "HTTP 503")

            # Verify that retry is not immediately available
            self.assertIsNone(database.get_pending_events())

            # Simulate time passing
            clock.return_value = 1100

            mock_post.return_value.status_code = 200

            process_next_event()

            event = database.get_event("evt_test")

            self.assertEqual(event["status"], "delivered")
            self.assertEqual(event["attempts"], 2)

    @patch("worker.requests.post")
    def test_maximum_retries(self, mock_post):

        mock_post.return_value.status_code = 500

        self.client.post("/events", json=self.event)

        with patch("worker.time.time", return_value=1000) as clock:

            for i in range(5):

                clock.return_value = 1000 + i * 100

                process_next_event()

        event = database.get_event("evt_test")

        self.assertEqual(event["status"], "failed")
        self.assertEqual(event["attempts"], 5)
        self.assertEqual(event["last_error"], "HTTP 500")
        self.assertEqual(mock_post.call_count, 5)
        self.assertIsNone(database.get_pending_events())


if __name__ == "__main__":
    unittest.main()