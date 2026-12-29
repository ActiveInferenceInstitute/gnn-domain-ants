"""Check the actual policy arguments, their digests and the resulting decisions."""

import unittest
from copy import deepcopy
from hashlib import sha256

from examples.trace import trace
from studies.decision_time import compare, run
from studies.primary import online as first
from studies.primary import operators as primary
from studies.primary import validation as primary_check
from studies.second import online as other
from studies.second import operators as second
from studies.second import validation as second_check
from vendor.gnn_execute.study import encode


class DecisionTimeTests(unittest.TestCase):
    def observed(self, key, world, p, arm):
        online = first if key == "primary" else other
        calls = []

        def make_policy():
            def inspect(view, settings, name):
                self.assertEqual(settings, {k: p[k] for k in online.POLICY_PARAMETERS})
                self.assertNotIn("seed", settings)
                self.assertEqual(name, arm)
                action = online.decide(view, settings, name)
                calls.append(
                    dict(
                        observation=deepcopy(view),
                        inputs=sha256(encode(view)).hexdigest(),
                        action=deepcopy(action),
                    )
                )
                # Mutating the policy's arguments cannot alter a receipt or the next call.
                view.clear()
                settings.clear()
                return action

            return inspect

        result = run(key, world, p | {"seed": 10001}, arm, policy_factory=make_policy)
        if key == "primary":
            for index, call in enumerate(calls):
                call["condition"] = index % len(world["conditions"])
        self.assertEqual(calls, result["steps"])
        return result

    def test_compatibility_with_both_generators_and_independent_scores(self):
        for key, op, check in (
            ("primary", primary, primary_check),
            ("second", second, second_check),
        ):
            for phase, patch in op.SPEC["settings"].items():
                p = op.SPEC["parameters"] | patch
                for generate in (op.generate, check.generate):
                    world = generate(10001, p)
                    for arm in (op.SPEC["baseline"], op.SPEC["proposal"]):
                        with self.subTest(key=key, phase=phase, generator=generate, arm=arm):
                            actual = self.observed(key, world, p, arm)["decision"]
                            expected = op.decide(op.observe(world, p), p, arm)
                            self.assertEqual(actual, expected)
                            score = check.score(world, actual, p)
                            for name, value in op.score(world, expected, p).items():
                                self.assertAlmostEqual(score[name], value, delta=1e-9)

    def test_development_pairs_score_both_rules_on_each_world(self):
        for key, op, check in (
            ("primary", primary, primary_check),
            ("second", second, second_check),
        ):
            seeds = [10002, 10001]
            baseline, proposal = op.SPEC["baseline"], op.SPEC["proposal"]
            p = op.SPEC["parameters"] | op.SPEC["settings"]["development"]
            report = compare(key, seeds)
            self.assertEqual(report["schema"], "gnn-decision-time-pairs/2026-12-29")
            self.assertEqual(report["phase"], "development")
            self.assertFalse(report["registered"])
            self.assertEqual(report["custom_arms"], [])
            self.assertEqual((report["baseline"], report["proposal"]), (baseline, proposal))
            self.assertEqual(report["direction"], op.SPEC["direction"])
            self.assertEqual(report["unit"], op.SPEC["unit"])
            self.assertEqual([row["seed"] for row in report["rows"]], seeds)
            gains = []
            for row in report["rows"]:
                self.assertNotIn("inputs", row)
                world = op.generate(row["seed"], p)
                for arm in (baseline, proposal):
                    result = row["arms"][arm]
                    actual = self.observed(key, world, p, arm)
                    self.assertEqual(result["steps"], actual["steps"])
                    self.assertEqual(result["decision"], actual["decision"])
                    independent = check.score(world, result["decision"], p)
                    for name in ("score", "recovery"):
                        self.assertAlmostEqual(result[name], independent[name], delta=1e-9)
                a, b = row["arms"][baseline], row["arms"][proposal]
                self.assertEqual(row["changed"], a["decision"] != b["decision"])
                gains.append(a["score"] - b["score"])  # Both studies minimize cost.
                self.assertEqual(row["gain"], gains[-1])
            self.assertEqual(report["mean_gain"], sum(gains) / len(gains))

    def test_comparison_requires_distinct_development_seeds(self):
        for seeds in ([], [10001, 10001], [60000], [9999], [10064], [10001.0]):
            with self.subTest(seeds=seeds), self.assertRaises(ValueError):
                compare("primary", seeds)

    def test_comparison_creates_new_policies_for_each_arm_and_seed(self):
        histories = []

        class Policy:
            def __init__(self):
                self.calls = []
                histories.append(self.calls)

            def __call__(self, view, settings, arm):
                self.calls.append((arm, deepcopy(view)))
                return [settings["foragers"], 0]

        report = compare("second", [10000, 10063], baseline_factory=Policy, proposal_factory=Policy)
        self.assertEqual(report["custom_arms"], [report["baseline"], report["proposal"]])
        expected = []
        for row in report["rows"]:
            for arm, result in row["arms"].items():
                expected.append([(arm, s["observation"]) for s in result["steps"]])
                self.assertGreater(len(result["steps"]), 1)
                self.assertTrue(
                    all(
                        s["action"] == [second.SPEC["parameters"]["foragers"], 0]
                        for s in result["steps"]
                    )
                )
            self.assertFalse(row["changed"])
            self.assertEqual(row["gain"], 0)
        self.assertEqual(histories, expected)
        shared = Policy()
        for factory in (lambda: shared, lambda: shared.__call__):
            with self.assertRaisesRegex(ValueError, "fresh callable"):
                compare("second", [10001], baseline_factory=factory, proposal_factory=factory)
            with self.assertRaisesRegex(ValueError, "fresh callable"):
                compare("second", [10001, 10002], proposal_factory=factory)

    def test_public_trace_uses_per_decision_inputs(self):
        for key, op in (("primary", primary), ("second", second)):
            row = trace(key)
            self.assertEqual(row["schema"], "gnn-decision-time/2026-12-29")
            self.assertEqual(
                (row["sample"], row["phase"], row["seed"]), ("historical", "stress", 60000)
            )
            self.assertFalse(row["registered"])
            self.assertEqual(row["custom_arms"], [])
            self.assertNotIn("inputs", row)
            p = op.SPEC["parameters"] | op.SPEC["settings"][row["phase"]]
            world = op.generate(row["seed"], p)
            for arm in (op.SPEC["baseline"], op.SPEC["proposal"]):
                result = self.observed(key, world, p, arm)
                self.assertTrue(result["steps"])
                self.assertEqual(row["arms"][arm], result | op.score(world, result["decision"], p))

    def test_future_marks_and_capacities_are_absent_across_conditions(self):
        p = primary.SPEC["parameters"] | dict(ticks=3)
        case = dict(
            marks=[[[1, 0.85]], [], [[0, 0.85]]],
            active_capacity=[[3, 3], [3, 3], [1, 1]],
            reserve_capacity=[1, 1, 2],
        )
        world = dict(conditions=[case, deepcopy(case)], task_demand=[0, 0, 1])
        world["conditions"][1]["marks"][0] = []
        changed = deepcopy(world)
        changed["conditions"][0]["marks"][2] = [[1, 0.85]]
        changed["conditions"][0]["active_capacity"][2] = [0, 0]
        changed["task_demand"] = [1, 1, 0]
        for arm in ("equal_marks", "calibrated_marks"):
            before = self.observed("primary", world, p, arm)["steps"]
            after = self.observed("primary", changed, p, arm)["steps"]
            self.assertEqual([s["observation"]["tick"] for s in before], [0, 0, 1, 1, 2, 2])
            for step in before:
                self.assertEqual(
                    set(step["observation"]),
                    {"tick", "marks", "active_capacity", "reserve_capacity", "previous"},
                )
            self.assertEqual(before[:4], after[:4])
            self.assertEqual([s["action"] for s in before[:4]], [1, 0, 1, 0])
            self.assertNotEqual(before[4]["inputs"], after[4]["inputs"])
            self.assertNotEqual(before[4]["action"], after[4]["action"])
            self.assertEqual(before[5], after[5])

    def test_future_probes_and_trails_are_released_only_on_their_tick(self):
        p = second.SPEC["parameters"] | dict(ticks=2)
        signals = dict(trail=[0.8, 0.5], probes=[0.8, 0.5])
        world = dict(route_signals=[signals, deepcopy(signals)])
        for arm, field in (("trail_following", "trail"), ("inspection_blend", "probes")):
            changed = deepcopy(world)
            changed["route_signals"][1][field] = [0.2, 0.9]
            before = self.observed("second", world, p, arm)["steps"]
            after = self.observed("second", changed, p, arm)["steps"]
            self.assertEqual(before[0]["observation"], signals | dict(tick=0))
            self.assertEqual(before[0], after[0])
            self.assertNotEqual(before[1]["inputs"], after[1]["inputs"])
            self.assertNotEqual(before[1]["action"], after[1]["action"])

    def test_stateful_rules_keep_marks_private_to_each_condition(self):
        p = primary.SPEC["parameters"] | dict(ticks=3)
        case = dict(marks=[[], [], []], active_capacity=[[3, 3]] * 3, reserve_capacity=[1] * 3)
        world = dict(conditions=[deepcopy(case), deepcopy(case)])
        world["conditions"][0]["marks"][0] = [[1, 0.85]]

        class Remember:
            def __init__(self):
                self.last = 0

            def __call__(self, view, settings, arm):
                if view["marks"]:
                    self.last = view["marks"][0][0]
                return self.last

        for arm in ("equal_marks", "calibrated_marks"):
            before = run("primary", world, p, arm, policy_factory=Remember)
            changed = deepcopy(world)
            changed["conditions"][0]["marks"][0] = [[0, 0.85]]
            after = run("primary", changed, p, arm, policy_factory=Remember)
            self.assertEqual(before["decision"]["reserve_assignment"], [[1, 1, 1], [0, 0, 0]])
            self.assertEqual(after["decision"]["reserve_assignment"], [[0, 0, 0], [0, 0, 0]])
            self.assertEqual([s["condition"] for s in before["steps"]], [0, 1] * 3)
            self.assertEqual(before["steps"][1::2], after["steps"][1::2])

        shared = Remember()
        with self.assertRaisesRegex(ValueError, "fresh callable"):
            run("primary", world, p, "equal_marks", policy_factory=lambda: shared)

    def test_custom_placement_becomes_the_next_tie_breaker(self):
        p = primary.SPEC["parameters"] | dict(ticks=2)
        case = dict(marks=[[], []], reserve_capacity=[1, 1], active_capacity=[[3, 3], [3, 3]])

        def place(view, settings, arm):
            return 1 if view["tick"] == 0 else first.decide(view, settings, arm)

        result = run(
            "primary", dict(conditions=[case]), p, "equal_marks", policy_factory=lambda: place
        )
        self.assertEqual(result["steps"][1]["observation"]["previous"], 1)
        self.assertEqual(result["decision"]["reserve_assignment"], [[1, 1]])

    def test_the_route_policy_cannot_see_the_disruption_schedule(self):
        p = second.SPEC["parameters"] | dict(ticks=1)
        world = dict(route_signals=[dict(trail=[0.8, 0.5], probes=[0.8, 0.5])])

        def inspect(view, settings, arm):
            self.assertEqual(set(settings), {"foragers", "probe_weight"})
            return other.decide(view, settings, arm)

        before = run("second", world, p, "inspection_blend", policy_factory=lambda: inspect)
        changed = p | dict(disruption=0, duration=1, obstruction=0.9)
        after = run("second", world, changed, "inspection_blend", policy_factory=lambda: inspect)
        self.assertEqual(before, after)
