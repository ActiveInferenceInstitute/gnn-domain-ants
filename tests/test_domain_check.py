import unittest
from fractions import Fraction

from scripts.domain_check import ROOT, probabilities, recompute, study_case


class EffortLabelStressTests(unittest.TestCase):
    def test_repeated_packet_law_reduces_to_one_label(self):
        for need, quiet in ((False, Fraction(2, 5)), (True, Fraction(3, 5))):
            repeated = probabilities(need, True)
            separate = probabilities(need, False)
            self.assertEqual(repeated[False, False], quiet)
            self.assertEqual(separate[False, False], quiet ** 2)
            self.assertEqual(sum(repeated.values()), sum(separate.values()))

    def test_no_duplicate_control_and_false_switch(self):
        independent = study_case(cue=2, duplicated=False)
        for branch in independent["branches"]:
            self.assertAlmostEqual(branch["scores"]["unique"], float(Fraction(branch["posterior_true"])))
            self.assertEqual(branch["scores"]["unique"], branch["scores"]["packets"])
        duplicate = study_case(cue=2, duplicated=True)
        quiet = duplicate["branches"][0]
        self.assertEqual(quiet["posterior_true"], "3/5")
        self.assertFalse(quiet["switches"]["unique"])
        self.assertTrue(quiet["switches"]["packets"])
        self.assertEqual(duplicate["conditional_false_switch_rate"]["packets"], "2/5")
        self.assertGreater(duplicate["log_loss_nats"]["packets"], duplicate["log_loss_nats"]["unique"])

    def test_reproduction(self):
        self.assertEqual(recompute(), (ROOT / "evidence/domain-check.json").read_bytes())
