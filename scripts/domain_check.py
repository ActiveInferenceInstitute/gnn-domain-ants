"""Stress-test the ant policy when non-quiet effort labels become observable."""

import json
import sys
from fractions import Fraction
from itertools import product
from math import fsum, log
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from gnn_ant_labor.allocation import SWITCH_AT, View  # noqa: E402
from gnn_ant_labor.demand import NEST  # noqa: E402
from gnn_ant_labor.encounters import (  # noqa: E402
    CUE_LIKELIHOOD_RATIO, PRIOR_HIGH, Encounter, demand_posterior,
)
from gnn_ant_labor.lineage import select  # noqa: E402

# These rates give the authored quiet and effort likelihood ratios, 3/2 and 2/3.
QUIET_PROBABILITY = {False: Fraction(2, 5), True: Fraction(3, 5)}
RULES = ("unique", "packets", "cue")


def probabilities(need, duplicated):
    quiet = QUIET_PROBABILITY[need]
    reading = {False: quiet, True: 1 - quiet}
    if duplicated:
        return {(label, label): chance for label, chance in reading.items()}
    return {labels: reading[labels[0]] * reading[labels[1]] for labels in product(reading, repeat=2)}


def study_case(cue, duplicated):
    prior = Fraction(str(PRIOR_HIGH))
    odds = prior / (1 - prior) * Fraction(str(CUE_LIKELIHOOD_RATIO[cue]))
    high = odds / (1 + odds)
    laws = {need: probabilities(need, duplicated) for need in QUIET_PROBABILITY}
    prior_mass = {False: 1 - high, True: high}
    branches = []
    log_losses = {rule: [] for rule in RULES}
    false_switches = dict.fromkeys(RULES, Fraction())
    true_switches = dict.fromkeys(RULES, Fraction())
    for labels in laws[False]:
        joint = {need: prior_mass[need] * law[labels] for need, law in laws.items()}
        correct = joint[True] / sum(joint.values())
        contacts = tuple(Encounter(0 if duplicated else i, label) for i, label in enumerate(labels))
        packet_contacts = tuple(Encounter(i, label) for i, label in enumerate(labels))
        view = View(NEST, 0, cue, contacts, 0, False, 0, 0, 0)
        reports = {"unique": contacts, "packets": packet_contacts, "cue": ()}
        scores = {}
        switches = {}
        for rule in RULES:
            p = demand_posterior(cue, reports[rule])
            action = select(rule, view, threshold=2).action
            scores[rule] = p
            switches[rule] = action == "switch"
            if switches[rule]:
                false_switches[rule] += laws[False][labels]
                true_switches[rule] += laws[True][labels]
            log_losses[rule].append(-float(joint[True]) * log(p) - float(joint[False]) * log(1 - p))
        branches.append({
            "effort_labels": labels, "posterior_true": str(correct), "scores": scores, "switches": switches,
        })
    return {
        "cue": cue, "duplicated_source": duplicated, "branches": branches,
        "conditional_false_switch_rate": {key: str(value) for key, value in false_switches.items()},
        "conditional_true_switch_rate": {key: str(value) for key, value in true_switches.items()},
        "log_loss_nats": {key: fsum(values) for key, values in log_losses.items()},
    }


def study():
    rows = [study_case(cue, duplicated) for cue, duplicated in product((1, 2), (False, True))]
    duplicate = rows[-1]
    penalty = duplicate["log_loss_nats"]["packets"] - duplicate["log_loss_nats"]["unique"]
    return {
        "schema": "gnn-ant-labor/effort-label-stress-v1",
        "question": "When both effort labels are possible, can a duplicate cause a switch without adding evidence?",
        "finding": (
            f"At cue two, packet counting adds {penalty:.6f} nats of expected log loss on duplicate "
            "sources. It switches on a repeated quiet label even when true need is low."
        ),
        "limitation": (
            "This is a one-decision counterfactual channel with authored class-conditional labels. "
            "It neither generates colony trajectories nor calibrates actual encounter behavior."
        ),
        "measures": {
            "switch_threshold": SWITCH_AT,
            "probability_quiet_low": str(QUIET_PROBABILITY[False]),
            "probability_quiet_high": str(QUIET_PROBABILITY[True]),
            "rows": rows,
        },
    }


def recompute():
    return (json.dumps(study(), indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


if __name__ == "__main__":
    (ROOT / "evidence/domain-check.json").write_bytes(recompute())
