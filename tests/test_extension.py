"""Check the duplicate-probability study and reserve endpoint."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.extension import recompute


class ReserveExtensionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.artifact = recompute()

    def test_reproduction(self):
        self.assertEqual(self.artifact, (ROOT / "evidence/extension.json").read_bytes())

    def test_activation_is_first_observed_service_in_both_arms(self):
        data = json.loads(self.artifact)
        for world in data["worlds"]:
            reserve = set(map(str, world["eligible_reserves"]))
            for arm in ("active", "sham"):
                for condition in world[arm]:
                    for row in condition.values():
                        ticks = row["first_task_ticks"]
                        self.assertLessEqual(set(ticks), reserve)
                        self.assertTrue(all(1 <= t <= 80 for t in ticks.values()))
                        self.assertEqual(row["activation_10"], sum(t <= 10 for t in ticks.values()) / len(reserve))
                        self.assertEqual(row["activation_final"], len(ticks) / len(reserve))
                        self.assertEqual(row["effort_labels"], 0)
