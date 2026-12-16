"""Vary repeat probability and source counting at matched removal checkpoints."""
import json
import sys
from copy import deepcopy
from pathlib import Path
from statistics import mean, stdev

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "tests")]
from gnn_ant_labor.demand import NEST, draw
from gnn_ant_labor.domain import initial, load, step
from gnn_ant_labor.lineage import select
from score_domain import walk

SEEDS = tuple(range(32, 48))
REPEATS = (0, 0.55, 1)
RULES = ("cue", "unique", "packets")


def simulate(seed, config):
    cut = config["baseline_ticks"]
    future = range(cut, cut + config["followup_ticks"])
    colony = initial(config)
    baseline_public, baseline_truth = zip(*(step(colony, seed, t, "threshold", config) for t in range(cut)))
    latency = config["switch_latency_ticks"]
    baseline, opening, travel = walk(
        baseline_public, baseline_truth, set(colony.workers), range(cut), [0, 0], latency
    )
    active = set().union(*(r["completed"] for r in baseline[-config["inactivity_window_ticks"]:]))
    ordered = sorted(active, key=lambda i: (draw(seed, "removal", i), i))
    removed = ordered[:config["removal_count"]]
    if len(removed) != config["removal_count"]:
        raise ArithmeticError("No matched active-removal arm")
    reserve = set(colony.workers) - active
    if not reserve:
        raise ArithmeticError("No initially inactive workers")
    matched_arrivals = None
    rows = {}
    for arm, exclusions in (("active", removed), ("sham", [])):
        checkpoint = deepcopy(colony)
        for identifier in exclusions:
            del checkpoint.workers[identifier]
        roster = set(checkpoint.workers)
        transit = {i: x for i, x in travel.items() if i in roster}
        rows[arm] = []
        for p in REPEATS:
            treatments = {}
            for rule in RULES:
                branch = deepcopy(checkpoint)
                conditions = config | {"duplicate_probability": p}
                observed, truth = zip(*(step(branch, seed, t, rule, conditions, decider=select) for t in future))
                ledger, _, _ = walk(observed, truth, roster, future, opening.copy(), latency, transit)
                arrivals = [r["arrivals"] for r in ledger]
                if matched_arrivals is not None and arrivals != matched_arrivals:
                    raise ArithmeticError("Unmatched arrival process")
                matched_arrivals = arrivals
                first = {}
                for elapsed, row in enumerate(ledger, start=1):
                    for identifier in reserve & set(row["completed"]):
                        first.setdefault(identifier, elapsed)
                reports = [e["pre_action"]["encounters"] for t in observed for e in t["events"]
                           if e["pre_action"]["zone"] == NEST]
                treatments[rule] = {
                    "backlog": sum(sum(r["closing"]) for r in ledger),
                    "first_task_ticks": first,
                    "activation_10": sum(t <= 10 for t in first.values()) / len(reserve),
                    "activation_final": len(first) / len(reserve),
                    "packets": sum(map(len, reports)),
                    "distinct_sources": sum(len({p["lineage"] for p in r}) for r in reports),
                    "effort_labels": sum(p["recent_effort"] for r in reports for p in r),
                }
            rows[arm].append(treatments)
        for control in ("cue", "packets"):
            # These policies ignore source identity. Counts and physical outcomes must agree.
            base = rows[arm][0][control]
            for condition in rows[arm]:
                for metric in ("backlog", "first_task_ticks", "packets"):
                    if condition[control][metric] != base[metric]:
                        raise ArithmeticError(f"{control} policy changed with duplicate probability")
    return {"seed": seed, "removed": removed, "eligible_reserves": sorted(reserve), **rows}


def summarize(values):
    return {"mean": mean(values), "se": stdev(values) / len(values) ** 0.5}


def build():
    config, digest, _ = load(ROOT / "fixtures/small.json")
    worlds = [simulate(seed, config) for seed in SEEDS]
    differences = []
    for i, p in enumerate(REPEATS):
        contrasts = {}
        for metric in ("backlog", "activation_10", "activation_final"):
            contrasts[metric] = summarize([
                (w["active"][i]["packets"][metric] - w["active"][i]["unique"][metric]) -
                (w["sham"][i]["packets"][metric] - w["sham"][i]["unique"][metric])
                for w in worlds
            ])
        differences.append({"repeat_probability": p, **contrasts})
    return {
        "config_sha256": digest, "repeat_probabilities": REPEATS, "worlds": worlds,
        "packet_minus_unique_active_minus_sham": differences,
        "plot": {
            "title": "Repeat probability and the cost of counting packets",
            "unit": "task-ticks of backlog",
            "labels": [f"{p:g}" for p in REPEATS],
            "values": [row["backlog"]["mean"] for row in differences],
            "caption": "Mean packet-minus-source backlog contrast after subtracting the sham contrast, across 16 matched removal histories.",
        },
    }


def recompute():
    return (json.dumps(build(), indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


if __name__ == "__main__":
    (ROOT / "evidence/extension.json").write_bytes(recompute())
