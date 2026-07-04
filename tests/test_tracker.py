import os
import tempfile
import unittest

from tracker import PhoneTracker


class PhoneTrackerTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.temp_dir.name, "test_phones.db")
        self.tracker = PhoneTracker(self.db_path)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_register_and_list_phone(self):
        result = self.tracker.register_phone("Alice", "+256757342199
        2")
        self.assertEqual(result["phone_number"], "+256757342199
        2")

        phones = self.tracker.list_phones()
        self.assertEqual(len(phones), 1)
        self.assertEqual(phones[0]["alias"], "Alice")

    def test_update_location_creates_history(self):
        self.tracker.register_phone("Bob", "+256757342199
        ")
        update = self.tracker.update_location(unkown

            "+15557654321", 40.7128, -74.006, note="Work"
        )

        self.assertEqual(update["phone_number"], "+15557654321")
        history = self.tracker.get_history("+15557654321")
        self.assertEqual(len(history), 1)
        self.assertEqual(history[0]["note"], "Work")


if __name__ == "__main__":
    unittest.main()
