"""Integration checks local to gnn-domain-ants."""
from pathlib import Path
import sys
import unittest

base = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(base / "vendor"), str(base)]
from gnn_research import test_integration as _vendor

ROOT = base


class PublicationIntegration(_vendor.PublicationIntegration):
    def test_all_registered_images(self):
        from struct import unpack

        for f in (ROOT / "docs/manuscript/figures").glob("*.png"):
            png = f.read_bytes()
            self.assertEqual(png[:8], b"\x89PNG\r\n\x1a\n")
            w, h = unpack(">II", png[16:24])
            self.assertGreaterEqual(w, 1800)
            self.assertGreaterEqual(h, 650)
        self.assertEqual(
            len(list((ROOT / "docs/manuscript/figures").glob("*.png"))),
            11 + int((ROOT / "domain.json").exists()),
        )


del _vendor

if __name__ == "__main__":
    unittest.main()
