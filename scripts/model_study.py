"""Match whole colony histories before changing how worker reports are counted."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))

from copy import deepcopy
from gnn_ant_labor.domain import encode, fingerprint, initial, load, step
from gnn_ant_labor.demand import draw
from gnn_ant_labor.lineage import select
from gnn_ant_labor.encounters import Encounter, demand_posterior
from gnn_ant_labor.demand import NEST
from reference import compute, read_model

sys.path.insert(0, str(ROOT / "tests"))
from score_domain import walk

RULES = ("unique", "packets", "cue")
SEEDS = (0, 1, 2, 17)


def seed_case(config, seed):
    cut = config["baseline_ticks"]
    latency = config["switch_latency_ticks"]
    base = initial(config)
    public, truth = zip(*(step(base, seed, t, "threshold", config) for t in range(cut)))
    baseline, opening, traveling = walk(public, truth, set(base.workers), range(cut), [0, 0], latency)
    active = set().union(*(r["completed"] for r in baseline[-config["inactivity_window_ticks"]:]))
    removed = sorted(active, key=lambda i: (draw(seed, "removal", i), i))[:config["removal_count"]]
    if len(removed) < config["removal_count"]:
        raise ValueError("Active removal unavailable for the requested baseline")
    case = {"seed": seed, "opening": opening, "removed": removed, "baseline_sha256": fingerprint(encode(public))}
    future = range(cut, cut + config["followup_ticks"])
    arrivals = None
    for arm, exclusions in (("active", removed), ("sham", [])):
        colony = deepcopy(base)
        for worker in exclusions:
            del colony.workers[worker]
        case[arm] = {}
        for rule in RULES:
            branch = deepcopy(colony)
            observed, audit = zip(*(step(branch, seed, t, rule, config, decider=select) for t in future))
            roster = set(colony.workers)
            transit = {i: status for i, status in traveling.items() if i in roster}
            rows, _, _ = walk(observed, audit, roster, future, opening.copy(), latency, transit)
            demands = [r["arrivals"] for r in rows]
            if arrivals is not None and demands != arrivals:
                raise ArithmeticError("Unmatched demand")
            arrivals = demands
            reports = [packet for tick in observed for event in tick["events"]
                       if event["pre_action"]["zone"] == NEST
                       for packet in event["pre_action"]["encounters"]]
            case[arm][rule] = {
                "nest_reports": len(reports),
                "nest_effort_reports": sum(packet["recent_effort"] for packet in reports),
                "backlog": sum(sum(r["closing"]) for r in rows),
                "arrivals": [sum(a) for a in demands],
                "completed": [len(r["completed"]) for r in rows],
                "inspections": sum(r["inspected"] for r in rows),
                "switches": sum(r["switched"] for r in rows),
                "trace_sha256": fingerprint(encode(observed)),
            }
    return case


def calibration_check():
    """Realize the quiet and busy likelihood ratios with normalized emissions."""
    conditioned = demand_posterior(2, ())
    params = read_model()["parameters"] | {
        "prior_yes": conditioned, "stay_yes": 1, "enter_yes": 0,
        "emission_yes": 0.6, "emission_no": 0.4,
    }
    result = compute(params)
    quiet, busy = Encounter(1, False), Encounter(2, True)
    for key, reports in (("first_posterior", (quiet,)), ("last_posterior", (quiet, busy))):
        if abs(result[key] - demand_posterior(2, reports)) > 1e-12:
            raise ArithmeticError("Normalized emission and odds calculations disagree")
    return {"parameters": params, "filter": result}


def build():
    config, digest, model = load(ROOT / "fixtures/small.json")
    cases = [seed_case(config, seed) for seed in SEEDS]
    changes = sum(row["active"]["unique"]["backlog"] > row["active"]["packets"]["backlog"] for row in cases)
    return {
        "question": "Can treating repeated encounter packets as distinct sources alter the post-removal backlog?",
        "finding": (f"Packet counting reduced backlog relative to source counting in {changes} of {len(cases)} "
                    "matched active-removal comparisons after a common threshold baseline."),
        "limitation": "Source identity is observed without error and the same synthetic population supplies each history.",
        "channel_check": calibration_check(),
        "nest_reports": sum(r[arm][rule]["nest_reports"] for r in cases for arm in ("active", "sham") for rule in RULES),
        "nest_effort_reports": sum(r[arm][rule]["nest_effort_reports"] for r in cases for arm in ("active", "sham") for rule in RULES),
        "baseline": "threshold", "cases": cases, "config_sha256": digest, "model_sha256": model,
    }

def recompute() -> bytes:
    return (json.dumps(build(), indent=2, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")


if __name__ == "__main__":
    (ROOT / "evidence/model-study.json").write_bytes(recompute())
