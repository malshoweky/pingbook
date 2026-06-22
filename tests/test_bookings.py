import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import config
from src.auth import verify_admin_password, verify_api_key
from src.db import init_db
from src.services.availability import get_open_slots, is_slot_available
from src.services.booking_service import cancel_booking, create_booking


class BookingTestCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
        self.tmp.close()
        config.DATABASE_PATH = self.tmp.name
        init_db()

    def tearDown(self):
        os.unlink(self.tmp.name)

    def test_create_and_cancel_booking(self):
        result = create_booking(
            table_id=1,
            player_name="Test Player",
            date_str="2024-07-01",
            start_time="10:00",
        )
        self.assertEqual(result["status"], "confirmed")

        slots = get_open_slots(1, "2024-07-01")
        self.assertNotIn("10:00", slots)

        cancel_booking(result["id"])
        slots_after = get_open_slots(1, "2024-07-01")
        self.assertIn("10:00", slots_after)

    def test_double_booking_rejected(self):
        create_booking(1, "Alice", "2024-07-02", "14:00")
        with self.assertRaises(ValueError):
            create_booking(1, "Bob", "2024-07-02", "14:00")


class AvailabilityTestCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
        self.tmp.close()
        config.DATABASE_PATH = self.tmp.name
        init_db()

    def tearDown(self):
        os.unlink(self.tmp.name)

    def test_open_slots_count(self):
        slots = get_open_slots(1, "2024-07-03")
        self.assertEqual(len(slots), 14)

    def test_slot_available_when_empty(self):
        self.assertTrue(is_slot_available(1, "2024-07-04", "09:00"))


class AuthTestCase(unittest.TestCase):
    def test_api_key_valid(self):
        self.assertTrue(verify_api_key({"X-API-Key": config.API_KEY}))

    def test_api_key_invalid(self):
        self.assertFalse(verify_api_key({"X-API-Key": "wrong"}))

    def test_admin_password_valid(self):
        self.assertTrue(verify_admin_password(config.ADMIN_PASSWORD))


if __name__ == "__main__":
    unittest.main()
