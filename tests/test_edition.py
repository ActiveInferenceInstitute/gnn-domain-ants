"""Manuscript edition checks local to gnn-domain-ants."""
from pathlib import Path
import json
import math
import re
import sys
import unittest

base = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(base / "vendor"), str(base)]
from gnn_research import test_edition as _vendor

ROOT = base
PAPER = ROOT / "docs/manuscript"
FIGURE_CHAPTERS = {
    "panel-1.png": "00a_plate.md",
    "panel-2.png": "00b_plate.md",
    "panel-3.png": "00c_plate.md",
    "panel-4.png": "00d_plate.md",
    "panel-5.png": "03_results.md",
    "panel-6.png": "03_results.md",
    "panel-7.png": "03_results.md",
    "paired.png": "03_results.md",
    "design.png": "02_methods.md",
    "sensitivity.png": "03_results.md",
    "evidence.png": "03_results.md",
}


class ManuscriptTests(_vendor.ManuscriptTests):
    def test_publication_inputs(self) -> None:
        pilot = json.loads((ROOT / "evidence/pilot.json").read_text())
        registry = json.loads((PAPER / "figures/figure_registry.json").read_text())
        rows = registry["figures"]
        self.assertEqual(len(rows), len(FIGURE_CHAPTERS))
        self.assertEqual({row["filename"] for row in rows}, set(FIGURE_CHAPTERS))
        self.assertEqual(len({row["label"] for row in rows}), len(rows))
        self.assertEqual(len(pilot["panels"]), 4)
        for panel in pilot["panels"]:
            self.assertEqual(len(panel["labels"]), len(panel["values"]))
            self.assertTrue(panel["values"])
            self.assertTrue(
                all(
                    type(n) in (int, float) and math.isfinite(n)
                    for n in panel["values"]
                )
            )
        extra = json.loads((ROOT / "evidence/robustness.json").read_text())
        plot = json.loads((ROOT / "evidence/extension.json").read_text())["plot"]
        from gnn_research.publication import comparison

        held = comparison(json.loads((ROOT / "evidence/generative.json").read_bytes()))
        for panel in (extra["panel"], plot, held):
            self.assertEqual(len(panel["labels"]), len(panel["values"]))
            self.assertTrue(
                all(
                    type(n) in (int, float) and math.isfinite(n)
                    for n in panel["values"]
                )
            )
        for filename, chapter_name in FIGURE_CHAPTERS.items():
            row = next(item for item in rows if item["filename"] == filename)
            self.assertEqual(row["generated_by"], "scripts/illustrate.py")
            self.assertTrue(row["caption"].strip())
            self.assertTrue(row["metadata"]["alt_text"].strip())
            self.assertGreater((PAPER / "figures" / filename).stat().st_size, 3000)
            chapter = (PAPER / chapter_name).read_text()
            for field in (row["label"], row["caption"], row["metadata"]["alt_text"]):
                self.assertIn(field, chapter, (filename, chapter_name))
        for i, panel in enumerate(pilot["panels"], 1):
            plate = (PAPER / f"00{chr(96 + i)}_plate.md").read_text()
            self.assertTrue(plate.startswith("# " + panel["title"] + "\n"))
        self.assertTrue((PAPER / "figures/cover.png").is_file())
        self.assertGreater((PAPER / "figures/cover.png").stat().st_size, 3000)


del _vendor

if __name__ == "__main__":
    unittest.main()
