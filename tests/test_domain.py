"""Worker-local information, conservation, and versioned matched replay."""

import json
import sys
import unittest
from copy import deepcopy
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory

from score_domain import digest, score

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from gnn_ant_labor.allocation import Decision, View, choose  # noqa: E402
from gnn_ant_labor.demand import NEST, settle  # noqa: E402
from gnn_ant_labor.domain import encode, initial, load, simulate, step  # noqa: E402
from gnn_ant_labor.encounters import Encounter, contacts, demand_posterior  # noqa: E402

CONFIG = ROOT / "fixtures" / "small.json"


class TestProcess(unittest.TestCase):
    def test_hand_computed_flow_and_floor(self) -> None:
        self.assertEqual(settle(2, 3, 4), (2, 3, 4, 1))
        self.assertEqual(settle(0, 0, 10), (0, 0, 0, 0))
        with self.assertRaisesRegex(ValueError, "nonnegative"):
            settle(-1, 0, 0)

    def test_zero_demand_simulated_tick(self) -> None:
        config, *_ = load(CONFIG)
        config["arrival_base"] = [0, 0]
        config["arrival_probability"] = [0, 0]
        state = initial(config)
        for tick in range(3):
            public, private = step(state, 17, tick, "inferred", config)
            self.assertEqual(private["serviced"], [[], []])
            self.assertEqual(state.queue, [0, 0])
            self.assertTrue(all(event["cost"]["effort"] == 0 for event in public["events"]))

    def test_lineage_posterior_and_failing_counterexample(self) -> None:
        report = Encounter(2, False)
        original = demand_posterior(2, (report,))
        # Prior odds 1/4, cue LR 4, quiet-contact LR 3/2 give odds 3/2.
        self.assertAlmostEqual(original, 3 / 5)
        self.assertEqual(demand_posterior(2, (report, report)), original)
        independent = demand_posterior(2, (report, Encounter(4, False)))
        self.assertAlmostEqual(independent, 9 / 13)
        self.assertGreater(independent, original)
        # Treating a replay as a new source would incorrectly clear the 0.65 switch threshold.
        self.assertLess(original, 0.65)
        self.assertGreater(independent, 0.65)
        with self.assertRaisesRegex(ValueError, "conflicting effort"):
            demand_posterior(2, (report, Encounter(2, True)))

    def test_duplicate_encounter_generator(self) -> None:
        args = (17, 0, 3, {3: False, 2: True})
        reports = contacts(*args, True, 1, 1)
        self.assertEqual(reports, (Encounter(2, True),) * 4)
        self.assertEqual(contacts(*args, True, 1, 1), reports)
        self.assertEqual(contacts(17, 0, 3, {3: False}, False, 1, 1), ())

    def test_allowed_update_and_forbidden_field(self) -> None:
        view = View(NEST, 0, 2, (Encounter(2, False),), 3, False, 0, 0, 45)
        self.assertEqual(choose("inferred", view, 3), Decision("inspect"))
        updated = replace(view, encounters=(*view.encounters, Encounter(4, False)))
        self.assertEqual(choose("inferred", updated, 3), Decision("switch", 0))
        self.assertEqual(choose("inferred", replace(view, queue_cue=None), 3), Decision("wait"))
        self.assertEqual(choose("inferred", replace(updated, travel_remaining=1), 3), Decision("wait"))
        with self.assertRaises(TypeError):
            replace(view, removal_category="active")
        with self.assertRaises(AttributeError):
            _ = view.inactive_label


class TestExperiment(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.public, cls.truth = simulate(CONFIG, 17, {"revision": "one"})
        cls.scored = score(cls.public, cls.truth)

    def test_interventions_and_sham(self) -> None:
        self.assertEqual(len(self.scored["runs"]), 9)
        for row in self.scored["runs"]:
            self.assertEqual(row["survivors"], 24 if row["arm"] == "sham" else 20)
        for run in self.truth["runs"]:
            self.assertEqual(len(run["baseline"]), 40)
            for arm in run["forks"]:
                self.assertEqual(len(arm["ticks"]), 80)
        stable = encode(self.public)
        self.assertNotIn(b"surviving_inactive", stable)
        self.assertNotIn(b'"removed"', stable)

    def run_constant_demand(self, demand: int) -> tuple[dict, dict]:
        config, *_ = load(CONFIG)
        config.update(arrival_base=[demand, demand], arrival_trials=0)
        with TemporaryDirectory() as directory:
            path = Path(directory) / "constant.json"
            path.write_bytes(encode(config))
            return simulate(path, 17)

    def test_whole_run_with_zero_demand(self) -> None:
        public, truth = self.run_constant_demand(0)
        for run in public["runs"]:
            active, inactive, sham = run["forks"]
            self.assertEqual(active["terminal"], "unavailable")
            self.assertEqual(active["ticks"], [])
            self.assertEqual([len(fork["ticks"]) for fork in (inactive, sham)], [80, 80])
        rows = score(public, truth)["runs"]
        self.assertEqual(len(rows), 9)
        for row in rows:
            self.assertEqual(row["baseline_tasks"], 0)
            if row["arm"] == "active":
                self.assertEqual(row["status"], "unavailable")
                self.assertEqual(row["eligible_workers"], 0)
                self.assertNotIn("tasks", row)
            else:
                self.assertEqual(row["survivors"], 24 if row["arm"] == "sham" else 20)
                self.assertEqual((row["tasks"], row["backlog_task_ticks"]), (0, 0))
                self.assertIsNone(row["recovery_tick"])

    def test_saturated_demand_keeps_feasible_forks(self) -> None:
        public, truth = self.run_constant_demand(20)
        rows = {(row["policy"], row["arm"]): row for row in score(public, truth)["runs"]}
        self.assertEqual(len(rows), 9)
        for policy in ("threshold", "inferred"):
            unavailable = rows[policy, "inactive"]
            self.assertEqual(unavailable["status"], "unavailable")
            self.assertLess(unavailable["eligible_workers"], unavailable["required_workers"])
            for arm, survivors in (("active", 20), ("sham", 24)):
                self.assertEqual(rows[policy, arm]["survivors"], survivors)
                self.assertEqual(rows[policy, arm]["arrivals"], 3200)
                self.assertGreater(rows[policy, arm]["tasks"], 0)
        self.assertEqual(rows["age", "sham"]["arrivals"], 3200)
        threshold = next(run for run in truth["runs"] if run["policy"] == "threshold")
        inactive = next(arm for arm in threshold["forks"] if arm["arm"] == "inactive")
        inactive["terminal"]["eligible_workers"] += 1
        with self.assertRaisesRegex(ValueError, "baseline eligibility"):
            score(public, truth)

    def test_fixed_seed_outcomes(self) -> None:
        data = {(row["policy"], row["arm"]): row for row in self.scored["runs"]}
        self.assertEqual(
            [data[policy, "active"]["backlog_task_ticks"] for policy in ("threshold", "age", "inferred")],
            [21, 223, 21],
        )
        self.assertEqual({row["tasks"] for row in data.values()}, {973})
        self.assertEqual(data["inferred", "inactive"]["activated"], 0)
        self.assertEqual(data["inferred", "active"]["activated"], 8)

    def test_replay_score_and_events(self) -> None:
        public, truth = simulate(CONFIG, 17, {"revision": "two"})
        stable = {key: value for key, value in self.public.items() if key != "execution"}
        public.pop("execution")
        self.assertEqual(encode(stable), encode(public))
        self.assertEqual(encode(self.truth), encode(truth))
        loaded_public = json.loads(encode(public))
        loaded_truth = json.loads(encode(truth))
        self.assertEqual(encode(self.scored), encode(score(loaded_public, loaded_truth)))

    def test_impossible_worker_and_flow_rejected(self) -> None:
        public = deepcopy(self.public)
        run = public["runs"][0]
        worker = self.truth["runs"][0]["forks"][0]["removed"][0]
        run["forks"][0]["ticks"][0]["events"][0]["worker"] = worker
        truth = self.truth | {"public_sha256": digest({
            key: value for key, value in public.items() if key != "execution"
        })}
        with self.assertRaisesRegex(ValueError, "Removed, missing or duplicate"):
            score(public, truth)
        truth = deepcopy(self.truth)
        truth["runs"][0]["forks"][0]["ticks"][0]["flow"][0]["closing"] += 1
        with self.assertRaisesRegex(ValueError, "Task flow fails conservation"):
            score(self.public, truth)


if __name__ == "__main__":
    unittest.main()
