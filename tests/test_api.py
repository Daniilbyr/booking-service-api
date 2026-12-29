import tempfile
from pathlib import Path
import unittest

from fastapi.testclient import TestClient
from booking_api.main import create_app


class BookingTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        db = Path(self.temp.name) / "test.db"
        self.client = TestClient(create_app(f"sqlite:///{db.as_posix()}"))
        self.client.__enter__()
        self.addCleanup(self.temp.cleanup)
        self.addCleanup(self.client.__exit__, None, None, None)
        self.booking = {
            "resource": "consultation",
            "starts_at": "2030-06-10T12:00:00+03:00",
            "customer_ref": "demo-user",
        }

    def test_create_and_list(self):
        response = self.client.post("/bookings", json=self.booking)
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["starts_at"], "2030-06-10T09:00:00+00:00")
        self.assertEqual(len(self.client.get("/bookings").json()), 1)

    def test_duplicate_slot(self):
        self.client.post("/bookings", json=self.booking)
        self.assertEqual(self.client.post("/bookings", json=self.booking).status_code, 409)

    def test_cancel_and_rebook(self):
        booking_id = self.client.post("/bookings", json=self.booking).json()["id"]
        response = self.client.post(f"/bookings/{booking_id}/cancel")
        self.assertFalse(response.json()["active"])
        self.assertEqual(self.client.post("/bookings", json=self.booking).status_code, 201)

    def test_missing_timezone(self):
        self.booking["starts_at"] = "2030-06-10T12:00:00"
        self.assertEqual(self.client.post("/bookings", json=self.booking).status_code, 422)

    def test_missing_booking(self):
        self.assertEqual(self.client.post("/bookings/999/cancel").status_code, 404)


if __name__ == "__main__":
    unittest.main()
