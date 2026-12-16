"""Audit paired recruitment under fixed demand and cue perturbations."""

import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "tests")]

from score_domain import score  # noqa: E402

from gnn_ant_labor.domain import simulate  # noqa: E402

SEEDS = (0, 1, 2, 17)
REGIMES = {
    "Fixture": {},
    "Rare cues": {"cue_missing_probability": 0.6},
    "High demand": {"arrival_base": [8, 8]},
}


def compare(public, private):
    scores = {(row["policy"], row["arm"]): row for row in score(public, private)["runs"]}
    traces = {run["policy"]: run["forks"] for run in public["runs"]}
    removed = {
        (run["policy"], arm["arm"]): arm.get("removed")
        for run in private["runs"] for arm in run["forks"]
    }
    results = []
    for idx, arm in enumerate(("active", "inactive", "sham")):
        threshold, inferred = (scores[policy, arm] for policy in ("threshold", "inferred"))
        both_feasible = all(row.get("status") != "unavailable" for row in (threshold, inferred))
        results.append({
            "arm": arm,
            "threshold": threshold,
            "inferred": inferred,
            "threshold_removed": removed["threshold", arm],
            "inferred_removed": removed["inferred", arm],
            "public_ticks_equal": (
                traces["threshold"][idx]["ticks"] == traces["inferred"][idx]["ticks"]
                if both_feasible else None
            ),
            "inferred_minus_threshold_task_ticks": (
                inferred["backlog_task_ticks"] - threshold["backlog_task_ticks"]
                if both_feasible else None
            ),
        })
    return results


def build():
    base = json.loads((ROOT / "fixtures" / "small.json").read_bytes())
    regimes = []
    with TemporaryDirectory() as scratch:
        fixture = Path(scratch) / "fixture.json"
        for label, changes in REGIMES.items():
            fixture.write_text(json.dumps(base | changes), encoding="utf-8")
            cases = [
                {"seed": seed, "arms": compare(*simulate(fixture, seed))}
                for seed in SEEDS
            ]
            active = [case["arms"][0]["inferred_minus_threshold_task_ticks"] for case in cases]
            feasible = [delta for delta in active if delta is not None]
            regimes.append({
                "label": label,
                "fixture_overrides": changes,
                "cases": cases,
                "active_feasible_pairs": len(feasible),
                "active_backlog_ties": feasible.count(0),
                "active_pairs_with_different_backlog": sum(delta != 0 for delta in feasible),
                "unavailable_arm_pairs": sum(
                    row["public_ticks_equal"] is None for case in cases for row in case["arms"]
                ),
            })

    differences = [row["active_pairs_with_different_backlog"] for row in regimes]
    return {
        "question": "Does the active-removal backlog tie persist across seeds and cue or demand perturbations?",
        "finding": (
            f"The cue-responsive policies differed in active-removal backlog in {sum(differences)} "
            f"of {sum(row['active_feasible_pairs'] for row in regimes)} feasible pairs."
        ),
        "limitation": "The comparison uses four seeds and three regimes of the same authored colony.",
        "base_fixture": base,
        "seeds": list(SEEDS),
        "regimes": regimes,
        "panel": {
            "title": "Active-removal backlog differences",
            "unit": "pairs with different backlog",
            "labels": [row["label"] for row in regimes],
            "values": differences,
            "caption": "Each bar counts matched series with unequal total backlog after removing active workers.",
        },
    }


def recompute() -> bytes:
    """Recompute the follow-up without changing the saved evidence."""
    result = build()
    return (json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")


if __name__ == "__main__":
    target = Path(__file__).resolve().parents[1] / "evidence/robustness.json"
    target.write_bytes(recompute())
