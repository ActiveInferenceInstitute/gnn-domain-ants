import json
from fractions import Fraction
import unittest

from scripts.model_study import ROOT, calibration_check, load, seed_case
from gnn_ant_labor.allocation import View
from gnn_ant_labor.encounters import Encounter
from gnn_ant_labor.lineage import select


class SourceTests(unittest.TestCase):
    def test_one_source_and_two_packets(self):
        quiet = Encounter(4, False)
        viewed = View(2, 0, 2, (quiet, quiet), 10, False, 0, 0, 50)
        # Cue two gives unit odds. A first report multiplies by 3/2.
        self.assertLess(Fraction(3, 5), Fraction(65, 100))
        self.assertGreater(Fraction(9, 13), Fraction(65, 100))
        self.assertEqual(select("unique", viewed, 3).action, "inspect")
        self.assertEqual(select("packets", viewed, 3).action, "switch")
        self.assertEqual(select("cue", viewed, 3).action, "inspect")

    def test_no_contacts_cannot_distinguish_fusion_rules(self):
        config, _, _ = load(ROOT / "fixtures/small.json")
        case = seed_case(config | {"encounter_rate": 0}, 17)
        for key in ("active", "sham"):
            self.assertEqual(case[key]["unique"], case[key]["packets"])
            self.assertEqual(case[key]["unique"], case[key]["cue"])

    def test_normalized_odds_and_structural_zero(self):
        result = calibration_check()
        self.assertAlmostEqual(result["filter"]["first_posterior"], 0.6)
        self.assertAlmostEqual(result["filter"]["last_posterior"], 0.5)
        data = json.loads((ROOT / "evidence/model-study.json").read_bytes())
        self.assertGreater(data["nest_reports"], 0)
        self.assertEqual(data["nest_effort_reports"], 0)

    def test_original_seed_and_ledger_reconstruction(self):
        cases = json.loads((ROOT / "evidence/model-study.json").read_bytes())["cases"]
        self.assertEqual(next(c for c in cases if c["seed"] == 17)["active"]["unique"]["backlog"], 21)
        for case in cases:
            for arm in ("active", "sham"):
                for method in ("unique", "packets", "cue"):
                    row = case[arm][method]
                    backlog = sum((80 - i) * (a - c) for i, (a, c) in enumerate(
                        zip(row["arrivals"], row["completed"], strict=True)
                    ))
                    self.assertEqual(row["backlog"], 80 * sum(case["opening"]) + backlog)
