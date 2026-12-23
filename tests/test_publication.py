"""Keep historical evidence and verify the preprint metadata at release."""

from pathlib import Path
import hashlib
import json
import re
import struct
import sys
import tomllib
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "vendor"), str(ROOT / "packages"), str(ROOT)]
from gnn_research import test_publication as previous
from scripts.number_equations import prepare


class PublicationTests(previous.PublicationTests):
    def test_unreleased_author_metadata(self):
        """Compare the historical reservation with the final DOI and byline."""
        r = json.loads((ROOT / "docs/manuscript/reservation.json").read_bytes())
        self.assertFalse(r["submitted"])
        self.assertEqual(r["file_count"], 0)
        self.assertEqual(
            r["title"], json.loads((ROOT / "evidence/pilot.json").read_bytes())["title"]
        )
        self.assertEqual(r["doi"], "10.5281/zenodo." + str(r["deposition_id"]))
        self.assertEqual(
            r["doi"], json.loads((ROOT / "publication.json").read_bytes())["doi"]
        )
        text = (ROOT / "docs/manuscript/config.yaml").read_text()
        for line in [
            "email: daniel@activeinference.institute",
            "orcid: 0000-0001-6232-9096",
            "release_status: published",
            "doi: " + r["doi"],
        ]:
            self.assertIn(line, text)
        self.assertNotIn("(reserved)", text)
        self.assertNotIn("doi_status:", text)

    def test_citation(self):
        project = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]
        x = json.loads((ROOT / "publication.json").read_bytes())
        self.assertEqual(project["version"], x["version"])
        for key in ["doi", "version", "title"]:
            self.assertIn(x[key], (ROOT / "CITATION.cff").read_text())
        self.assertEqual(
            (ROOT / "README.md").read_text().splitlines()[0], "# " + x["title"]
        )

    def test_sensitivity_bindings(self):
        data = json.loads((ROOT / "data/measurements.json").read_bytes())
        self.assertIn("exploratory/margins.json", data["exploratory_sources"])
        for k, v in data["exploratory_sources"].items():
            self.assertEqual(
                hashlib.sha256((ROOT / k).read_bytes()).hexdigest(), v["sha256"]
            )
            self.assertEqual(json.loads((ROOT / k).read_bytes()), v["data"])
        if (ROOT / "domain.json").exists():
            for k in ("primary", "second"):
                x = json.loads((ROOT / "exploratory" / (k + ".json")).read_bytes())
                old = json.loads(
                    (ROOT / "evidence" / ("public-" + k + ".json")).read_bytes()
                )
                self.assertEqual(x["labels"], old["labels"])
                self.assertTrue(x["exploratory"])
                self.assertFalse(x["smoke"])
                self.assertEqual(x["n"], 512)
                self.assertEqual(len(x["levels"]) * 2, len(x["cells"]))
                for i, name in ((0, "stress"), (len(x["levels"]) - 1, "restored")):
                    self.assertEqual(
                        x["cells"][i]["gain"], old["phases"][name]["summary"]["gain"]
                    )
        self.assertIn("studies/primary/design.json", data["inputs"])
        self.assertIn("studies/second/design.json", data["inputs"])

    def test_component_bindings(self):
        for p, h in json.loads((ROOT / "publication.json").read_bytes())[
            "components"
        ].items():
            self.assertEqual(hashlib.sha256((ROOT / p).read_bytes()).hexdigest(), h, p)

    def test_formal_inventory_and_auto_numbering(self):
        paper = ROOT / "docs/manuscript"
        chapters = sorted(paper.glob("0*.md"))
        text = "\n".join(path.read_text() for path in chapters)
        kind_title = {
            "def": "definition",
            "prop": "proposition",
            "thm": "theorem",
            "lem": "lemma",
            "cor": "corollary",
            "rem": "remark",
            "ax": "axiom",
            "claim": "claim",
            "ex": "example",
        }
        blocks = re.findall(
            r"^::: \{#((?:def|prop|thm|lem|cor|rem|ax|claim|ex):[\w-]+) \.(\w+) title=\"([^\"]+)\"\}\n(.+?)\n:::\s*$",
            text,
            re.M | re.S,
        )
        self.assertGreaterEqual(len(blocks), 8)
        declared_labels = re.findall(
            r"^::: \{#((?:def|prop|thm|lem|cor|rem|ax|claim|ex):[\w-]+)",
            text,
            re.M,
        )
        self.assertEqual(len(declared_labels), len(set(declared_labels)), declared_labels)
        self.assertEqual(len(blocks), len(declared_labels))
        self.assertNotRegex(
            text,
            r"\b(?:Definition|Proposition|Theorem|Lemma|Corollary|Remark|Axiom|Claim|Example)\s+\d+\b",
        )
        self.assertNotRegex(text, r"\\tag\{|\\nonumber\b|\\notag\b")
        self.assertEqual(text.count(":::"), 2 * len(blocks))
        for key, kind, title, body in blocks:
            prefix = key.split(":", 1)[0]
            self.assertIn(prefix, kind_title)
            self.assertEqual(kind, kind_title[prefix], key)
            self.assertTrue(title.strip())
            self.assertTrue(body.strip())
            self.assertGreaterEqual(
                len(re.findall(r"@" + re.escape(key) + r"(?![\w:-])", text)),
                1,
                f"formal block not referenced: {key}",
            )
        for required in (
            "def:reserve-activation",
            "def:information-boundary",
            "def:primary-contrast",
            "prop:ant-duplicate-posterior",
            "prop:copy-recruitment-threshold",
            "prop:trail-retention-excess",
            "prop:omission-bound",
            "ex:exact-copy-microcase",
        ):
            self.assertIn(required, declared_labels)

    def test_figures_tables_and_equations_cross_referenced(self):
        paper = ROOT / "docs/manuscript"
        chapters = [p for p in sorted(paper.glob("0*.md"))]
        text = "\n".join(path.read_text() for path in chapters)
        labels = prepare()
        self.assertGreaterEqual(len(labels), 13)
        self.assertEqual(len(labels), len(set(labels)))
        for key in labels:
            self.assertGreaterEqual(
                text.count("@eq:" + key), 1, f"equation not referenced: {key}"
            )
            self.assertIn(f"{{#eq:{key}}}", text)
        tables = re.findall(r"\{#tbl:([\w-]+)\}", text)
        self.assertGreaterEqual(len(tables), 10)
        self.assertEqual(len(tables), len(set(tables)))
        for key in tables:
            self.assertGreaterEqual(
                text.count(f"[@tbl:{key}]"), 1, f"table not referenced: {key}"
            )
            # Caption line sits directly below its pipe table.
            pattern = rf"^\|[^\n]*\|\n(?:^\|[^\n]*\|\n)+: .+ \{{#tbl:{re.escape(key)}\}}$"
            self.assertTrue(
                re.search(pattern, text, re.M),
                f"table caption not directly below table: {key}",
            )
        registry = json.loads((paper / "figures/figure_registry.json").read_text())
        records = registry["figures"]
        self.assertEqual(len(records), 11)
        self.assertEqual(len({r["label"] for r in records}), 11)
        for record in records:
            label = record["label"]
            self.assertGreaterEqual(
                text.count(f"[@fig:{label.split(':', 1)[1]}]"),
                1,
                f"figure not referenced: {label}",
            )
            self.assertTrue((paper / "figures" / record["filename"]).is_file())
            self.assertTrue(record["metadata"]["alt_text"].strip())
            self.assertEqual(record["generated_by"], "scripts/illustrate.py")
        for required in ("fig:design", "fig:sensitivity", "fig:evidence"):
            self.assertIn(required, {r["label"] for r in records})
        cover = (paper / "figures/cover.png").read_bytes()
        self.assertEqual(cover[:8], b"\x89PNG\r\n\x1a\n")
        width, height = struct.unpack(">II", cover[16:24])
        self.assertGreaterEqual(width, 1800)
        self.assertGreaterEqual(height, 900)
        self.assertEqual(cover[24:26], bytes([8, 2]))  # 8-bit RGB truecolour
        publication = json.loads((ROOT / "publication.json").read_bytes())
        self.assertEqual(publication["heading"], "Reliable contacts and fresh inspections improve simulated allocation")
        self.assertIn("Graphical abstract", publication["alt"])
        self.assertIn("0.06072", publication["alt"])
        self.assertIn("0.5837", publication["alt"])


if __name__ == "__main__":
    unittest.main()
