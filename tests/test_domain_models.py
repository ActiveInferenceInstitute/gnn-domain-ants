import unittest

from studies.primary import operators as reserve
from studies.second import operators as routes


class ReserveTest(unittest.TestCase):
    def test_weighted_contact_and_flow(self):
        p = dict(reserve.SPEC["parameters"], checkpoint=0)
        case = dict(marks=[[[0, 0.51], [0, 0.51], [1, 0.85]]],
                    reserve_capacity=[2], active_capacity=[[1, 1]])
        world = dict(conditions=[case], task_demand=[1])
        view = reserve.observe(world, p)
        self.assertNotIn("task_demand", view)
        baseline = reserve.decide(view, p, "equal_marks")
        proposal = reserve.decide(view, p, "calibrated_marks")
        self.assertEqual(baseline["reserve_assignment"], [[0]])
        self.assertEqual(proposal["reserve_assignment"], [[1]])
        self.assertEqual(reserve.score(world, baseline, p), {"score": 2, "recovery": 2})
        self.assertAlmostEqual(reserve.score(world, proposal, p)["score"], 0.18)
        self.assertEqual(reserve.score(world, proposal, p)["recovery"], 0)

    def test_frequency_reliability_and_capacity_are_crossed(self):
        p = reserve.SPEC["parameters"]
        cases = reserve.generate(75, p)["conditions"]
        self.assertEqual(len(cases), 8)
        self.assertEqual(cases[0]["marks"], cases[1]["marks"])
        self.assertNotEqual(cases[0]["active_capacity"], cases[1]["active_capacity"])
        self.assertEqual(cases[0]["active_capacity"], cases[2]["active_capacity"])
        self.assertEqual([len(row) for row in cases[0]["marks"]], [len(row) for row in cases[2]["marks"]])
        self.assertTrue(all(len(a) <= len(b) for a, b in zip(cases[0]["marks"], cases[4]["marks"])))

    def test_empty_signal_retains_assignment(self):
        p = reserve.SPEC["parameters"]
        obs = {"conditions": [{"marks": [[[1, 0.9]], [], [[0, 0.5]]]}]}
        self.assertEqual(reserve.decide(obs, p, "calibrated_marks")["reserve_assignment"], [[1, 1, 1]])


class RouteTest(unittest.TestCase):
    def test_stale_trail_and_inspection(self):
        p = dict(routes.SPEC["parameters"], disruption=0)
        world = {"route_signals": [{"trail": [0.8, 0.5], "probes": [0.2, 0.7]}],
                 "route_yield": [[0.2, 0.7]]}
        view = routes.observe(world, p)
        self.assertEqual(set(view), {"route_signals"})
        old = routes.decide(view, p, "trail_following")
        newer = routes.decide(view, p, "inspection_blend")
        self.assertAlmostEqual(routes.score(world, old, p)["score"], 2.5)
        self.assertEqual(routes.score(world, newer, p), {"score": 0, "recovery": 0})
        self.assertEqual(routes.decide(view, dict(p, probe_weight=0), "inspection_blend"), old)

    def test_first_obstruction_tick_has_old_trail(self):
        p = dict(routes.SPEC["parameters"], disruption=0, probe_noise=0)
        world = routes.generate(11, p)
        first, second = world["route_signals"][:2]
        self.assertEqual(max(first["trail"]), p["advantaged"])
        self.assertEqual(first["probes"], world["route_yield"][0])
        for old, new, updated in zip(first["trail"], first["probes"], second["trail"]):
            self.assertAlmostEqual(updated, p["retention"] * old + (1 - p["retention"]) * new)


if __name__ == "__main__":
    unittest.main()
