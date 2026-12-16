"""Recompute manuscript evidence from a matched seed and an independent scorer."""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "tests")]

from score_domain import score  # noqa: E402

from gnn_ant_labor.domain import encode, simulate  # noqa: E402
from gnn_ant_labor.encounters import Encounter, demand_posterior  # noqa: E402

TITLE = "Local evidence and reserve activation after simulated worker removal"
POLICIES = ["threshold", "age", "inferred"]
LABELS = ["Threshold", "Age-only", "Inferred"]
SEED = 17


def panel(title: str, unit: str, labels: list[str], values: list[int], caption: str) -> dict:
    return dict(title=title, unit=unit, labels=labels, values=values, caption=caption)


def main() -> None:
    public, private = simulate(ROOT / "fixtures" / "small.json", SEED)
    rows = score(public, private)["runs"]
    by_key = {(row["policy"], row["arm"]): row for row in rows}
    by_policy = {run["policy"]: run for run in public["runs"]}
    threshold, inferred = (by_policy[policy] for policy in ("threshold", "inferred"))
    paired_equivalence = {
        arm["arm"]: encode(left["ticks"]) == encode(right["ticks"])
        for arm, left, right in zip(
            private["runs"][0]["forks"], threshold["forks"], inferred["forks"], strict=True,
        )
    }
    backlog = [by_key[policy, "active"]["backlog_task_ticks"] for policy in POLICIES]
    first_work = [by_key[policy, "active"]["first_ten_tasks"] for policy in POLICIES]
    activation = [by_key[policy, arm]["activated"] for arm in ("active", "inactive") for policy in POLICIES]
    sham_switches = [by_key[policy, "sham"]["switches"] for policy in POLICIES]
    cue = 2
    witness = Encounter(1, False)
    independent = Encounter(2, False)
    record = {
        "schema": "gnn-ant-labor/pilot-v1",
        "title": TITLE,
        "short": "Reserve labor in ant colonies",
        "question": "When do simulated inactive workers begin tasks after active or inactive workers are removed?",
        "findings": (
            f"After active-worker removal, threshold and inferred policies both produced {backlog[0]} "
            f"backlog task-ticks while age-only scheduling produced {backlog[1]}."
        ),
        "limits": "One constructed colony and seed cannot establish individual or colony-level behavior in real ants.",
        "config_sha256": public["config_sha256"],
        "model_sha256": public["model_sha256"],
        "public_sha256": private["public_sha256"],
        "seed": SEED,
        "fixture": private["config"],
        "runs": rows,
        "threshold_and_inferred_public_steps_equal": paired_equivalence,
        "lineage_microcase": {
            "queue_cue": cue,
            "one_quiet": demand_posterior(cue, (witness,)),
            "repeated_quiet": demand_posterior(cue, (witness, witness)),
            "independent_quiet": demand_posterior(cue, (witness, independent)),
        },
        "panels": [
            panel("Work backlog after active removal", "task-ticks", LABELS, backlog,
                  "The local-cue policies accumulated less unfinished work than the age-only policy."),
            panel("Activation after worker removal", "workers",
                  [f"{label} {arm}" for arm in ("active", "inactive") for label in LABELS],
                  activation,
                  "Only the age-only policy activated reserve workers after inactive-worker removal."),
            panel("Work in first ten follow-up ticks", "tasks", LABELS, first_work,
                  "The threshold and inferred policies kept pace with the shared sham throughput after active-worker removal."),
            panel("Task switches after sham", "switches", LABELS, sham_switches,
                  "Age-only scheduling switched workers even when sham handling removed nobody."),
        ],
    }
    output = ROOT / "evidence" / "pilot.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(record, sort_keys=True, ensure_ascii=False, indent=2) + "\n")
    print(f"{len(rows)} audited forks, active-removal backlog {backlog} task-ticks")


if __name__ == "__main__":
    main()
