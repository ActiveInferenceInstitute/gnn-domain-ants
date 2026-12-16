from collections import Counter
import unittest

from scripts import generative as study


class AntStudyTests(unittest.TestCase):
    def test_duplicate_evidence_recovers_single_source_posterior(self):
        single = ((0, True),)
        same = single * 3
        self.assertEqual(study.inferred_high(0.5, same), study.inferred_high(0.5, single))
        self.assertGreater(study.inferred_high(0.5, same, unique=False), 0.98)
        self.assertAlmostEqual(study.inferred_high(0.5, ((0, True), (1, False))), 0.5)

    def test_queue_conservation_and_idle_capacity(self):
        for q, a, c in ((3, 4, 5), (3, 4, 20), (0, 0, 3), (3, 2, 0)):
            remain, served = study.service_queue(q, a, c)
            self.assertEqual(remain + served, q + a)
            self.assertTrue(0 <= served <= c)

    def test_shuffling_keeps_frequency_lineages_and_packet_histogram(self):
        shocks = study.make_world(50000, study.SPEC["heldout"])
        a, b = shocks["marks"], shocks["shuffled"]
        self.assertNotEqual(a, b)
        for left, right in zip(a, b):
            self.assertEqual([(task, src, n) for task, src, _, n in left],
                             [(task, src, n) for task, src, _, n in right])
        self.assertEqual(Counter((task, label) for row in a for task, _, label in study.packets(row)),
                         Counter((task, label) for row in b for task, _, label in study.packets(row)))

    def test_shared_checkpoint_and_no_reentry(self):
        world = study.world(50002, study.SPEC["heldout"])
        policies = world["public"]
        first = policies["lineage"][0]
        for policy in ("frequency", "packets", "shuffled"):
            self.assertEqual(policies[policy][0]["cue"], first["cue"])
            self.assertEqual(policies[policy][0]["workers"], first["workers"])
        for removed in world["truth"]["removed"]:
            for row in policies["lineage"]:
                self.assertEqual(row["workers"][removed], -1)
                self.assertTrue(row["move"] is None or row["move"][0] != removed)

    def test_allocations_are_reversible(self):
        study_skills = [(2, 0), (0, 2)]
        self.assertEqual(study.reassign((study.POOL, study.POOL), study_skills, (8, 0), (0.8, 0.1)), (0, 0))
        self.assertEqual(study.reassign((0, study.POOL), study_skills, (0, 0), (0, 0)), (1, 1))
        self.assertEqual(study.reassign((0, 0), [(2, 0), (2, 0)], (0, 0), (0, 0)), (0, study.POOL))

    def test_public_trace_has_no_latent_inputs(self):
        world = study.world(50002, study.SPEC["heldout"])
        for rows in world["public"].values():
            for row in rows:
                self.assertEqual(set(row), {"t", "cue", "workers", "packets", "belief", "move"})
