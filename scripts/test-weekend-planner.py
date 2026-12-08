"""Static regression checks for the outing catalog. Run from repository root."""
import json
from pathlib import Path
import unittest

SOURCE = Path("la-trottola/assets/weekend-picks.js").read_text()
PLACES = json.loads(SOURCE.split("const places=", 1)[1].split(";const accessHints=", 1)[0])
TASKS = json.loads(SOURCE.split("const activityTasks=", 1)[1].split(";\nfunction permutations", 1)[0])
LIMITS = {"2 hours": 120, "Half day": 240, "Full day": 480}

class PlannerTests(unittest.TestCase):
    def test_unique_names(self):
        self.assertEqual(len(PLACES), len({p["n"] for p in PLACES}))
    def test_schedule_budget(self):
        for p in PLACES:
            with self.subTest(place=p["n"]):
                self.assertLessEqual(2*p["drive"] + sum(t[1] for t in TASKS[p["n"]]), LIMITS[p["tier"]])
    def test_all_tiers(self):
        self.assertEqual({p["tier"] for p in PLACES}, set(LIMITS))
    def test_screening_guard_present(self):
        self.assertIn("all=all.filter(p=>!p.screenedOut)", SOURCE)
        self.assertIn("screenedOut:true", SOURCE)
    def test_booking_labels_present(self):
        self.assertIn("Tickets / reservations:", SOURCE)
        self.assertIn("The Quiet Edit", SOURCE)

if __name__ == "__main__":
    unittest.main()
