import json
import unittest
from pathlib import Path

from scripts.robustness import ROOT, compare, simulate


class RobustnessTests(unittest.TestCase):
    def test_active_backlog_delta_agrees_with_queue_ledger(self):
        public, evaluator = simulate(ROOT / "fixtures" / "small.json", 0)
        flows = {
            run["policy"]: sum(
                queue["closing"] for arm in run["forks"] if arm["arm"] == "active"
                for tick in arm["ticks"] for queue in tick["flow"]
            )
            for run in evaluator["runs"]
        }
        active = compare(public, evaluator)[0]
        self.assertEqual(
            active["inferred_minus_threshold_task_ticks"], flows["inferred"] - flows["threshold"]
        )
        self.assertEqual(active["inferred_minus_threshold_task_ticks"], -35)

    def test_unavailable_arms_are_distinct_from_ties(self):
        path = Path(ROOT, "evidence", "robustness.json")
        document = json.loads(path.read_bytes())
        high = next(row for row in document["regimes"] if row["label"] == "High demand")
        self.assertEqual(high["unavailable_arm_pairs"], 4)
        for case in high["cases"]:
            active, inactive, sham = case["arms"]
            self.assertIsNone(inactive["public_ticks_equal"])
            self.assertIsNone(inactive["inferred_minus_threshold_task_ticks"])
            self.assertTrue(any(
                row.get("eligible_workers", 4) < 4
                for row in (inactive["threshold"], inactive["inferred"])
            ))
            self.assertIsNotNone(active["inferred_minus_threshold_task_ticks"])
            self.assertIsNotNone(sham["inferred_minus_threshold_task_ticks"])
