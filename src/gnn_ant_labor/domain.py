"""Generate matched reserve-labor timelines and separate evaluator records."""

import json
from copy import deepcopy
from dataclasses import asdict, dataclass, fields
from hashlib import sha256
from pathlib import Path

from .allocation import ACTIONS, INSPECT_AT, POLICIES, SWITCH_AT, View, choose
from .demand import NEST, TASKS, ZONES, arrivals, draw, settle
from .encounters import (
    CUE_LIKELIHOOD_RATIO,
    ENCOUNTER_LIKELIHOOD_RATIO,
    PRIOR_HIGH,
    contacts,
)

ROOT = Path(__file__).resolve().parents[2]
ARMS = ("active", "inactive", "sham")
BINDING = {
    "axes": {
        "task": list(TASKS), "zone": list(ZONES), "arm": list(ARMS),
        "demand": ["normal", "high"], "decisions": list(ACTIONS), "policies": list(POLICIES),
        "queue_cue": [None, 0, 1, 2, 3], "effort": [False, True],
    },
    "prior": [1 - PRIOR_HIGH, PRIOR_HIGH],
    "cue_likelihood_ratios": list(CUE_LIKELIHOOD_RATIO.values()),
    "encounter_likelihood_ratios": list(ENCOUNTER_LIKELIHOOD_RATIO.values()),
    "posterior_thresholds": [INSPECT_AT, SWITCH_AT],
    "clock": "synchronous discrete ticks, 40 baseline plus 80 follow-up",
    "view": [field.name for field in fields(View)],
}


def encode(value: object) -> bytes:
    return (json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":")) + "\n").encode()


def fingerprint(raw: bytes) -> str:
    return sha256(raw).hexdigest()


def load(path: Path) -> tuple[dict, str, str]:
    raw = path.read_bytes()
    config = json.loads(raw)
    fixed = (config["workers"], config["baseline_ticks"], config["followup_ticks"], config["cue_cap"])
    if config["schema"] != "gnn-ant-labor/experiment-v1" or fixed != (24, 40, 80, 3):
        raise ValueError("Expected the v1 24-worker, 40+80-tick fixture")
    counts = config["initial_workers_by_zone"]
    if len(counts) != len(ZONES) or any(x < 0 for x in counts) or sum(counts) != config["workers"]:
        raise ValueError("Initial worker counts must partition the colony")
    if (
        not 0 < config["removal_count"] <= min(counts)
        or not 0 < config["inactivity_window_ticks"] <= config["baseline_ticks"]
        or config["switch_latency_ticks"] < 1
        or not 1 <= config["threshold_cue"] <= config["cue_cap"]
        or config["earliest_age_ticks"] < 1
        or not 1 <= config["recovery_window_ticks"] <= config["followup_ticks"]
    ):
        raise ValueError("Invalid intervention or action parameters")
    if not 0 < config["recovery_fraction"] <= 1:
        raise ValueError("Invalid recovery fraction")
    if len(config["arrival_probability"]) != len(TASKS) or len(config["arrival_base"]) != len(TASKS):
        raise ValueError("Two arrival parameter sets are required")
    rates = [
        *config["arrival_probability"], config["encounter_rate"],
        config["duplicate_probability"], config["cue_missing_probability"],
    ]
    if (
        any(not 0 <= rate <= 1 for rate in rates)
        or config["arrival_trials"] < 0
        or any(value < 0 for value in config["arrival_base"])
    ):
        raise ValueError("Invalid demand or observation rate")
    model_path = ROOT / "models" / "reserve-labor.gnn.md"
    model_hash = fingerprint(model_path.read_bytes())
    binding = json.loads(model_path.with_name("reserve-labor.binding.json").read_bytes())
    if binding["source_sha256"] != model_hash or binding["runtime"] != BINDING:
        raise ValueError("GNN runtime does not match its pinned model binding")
    return config, fingerprint(raw), model_hash


@dataclass(slots=True)
class Worker:
    identifier: int
    zone: int
    last_effort: int | None = None
    pending_task: int | None = None
    ready_tick: int = 0
    inspected: bool = False


@dataclass(slots=True)
class Colony:
    workers: dict[int, Worker]
    queue: list[int]


def initial(config: dict) -> Colony:
    zones = [
        zone for zone, count in enumerate(config["initial_workers_by_zone"])
        for _ in range(count)
    ]
    return Colony({identifier: Worker(identifier, zone) for identifier, zone in enumerate(zones)},
                  [0] * len(TASKS))


def observe(
    worker: Worker, colony: Colony, peers: dict[int, bool], config: dict, seed: int, tick: int,
) -> View:
    identifier = worker.identifier
    travel = max(0, worker.ready_tick - tick) if worker.pending_task is not None else 0
    cue_task = (identifier + tick) % len(TASKS) if worker.zone == NEST else worker.zone
    cue_missing = travel or draw(seed, "cue-missing", tick, identifier) < config["cue_missing_probability"]
    cue = None if cue_missing else min(colony.queue[cue_task], config["cue_cap"])
    sightings = () if travel else contacts(
        seed, tick, identifier, peers, worker.inspected,
        config["encounter_rate"], config["duplicate_probability"],
    )
    if worker.last_effort is None:
        idle_ticks = tick
    else:
        idle_ticks = tick - worker.last_effort - 1
    return View(
        worker.zone, cue_task, cue, sightings, idle_ticks, worker.inspected, travel,
        identifier % len(TASKS), config["earliest_age_ticks"] + identifier % 7,
    )


def step(
    colony: Colony, seed: int, tick: int, policy: str, config: dict, *, decider=choose,
) -> tuple[dict, dict]:
    """Advance one tick. The alternative decider sees the same frozen worker view."""
    workers = colony.workers
    for worker in workers.values():
        if worker.pending_task is not None and worker.ready_tick <= tick:
            worker.zone = worker.pending_task
            worker.pending_task = None
    zones: list[dict[int, bool]] = [{} for _ in ZONES]
    for worker in workers.values():
        if worker.pending_task is None:
            zones[worker.zone][worker.identifier] = worker.last_effort == tick - 1
    views = {
        identifier: observe(worker, colony, zones[worker.zone], config, seed, tick)
        for identifier, worker in workers.items()
    }
    decisions = {
        identifier: decider(policy, view, config["threshold_cue"])
        for identifier, view in views.items()
    }
    for identifier, decision in decisions.items():
        worker = workers[identifier]
        worker.inspected = decision.action == "inspect"
        if decision.action == "switch":
            worker.pending_task = decision.task
            worker.ready_tick = tick + config["switch_latency_ticks"]

    additions = arrivals(
        seed, tick, config["arrival_base"], config["arrival_trials"], config["arrival_probability"],
    )
    completed = set()
    flows = []
    serviced = []
    for task, new in enumerate(additions):
        available = [
            identifier for identifier, action in decisions.items()
            if action.action == "persist" and action.task == task
        ]
        available.sort(key=lambda identifier: (draw(seed, "service", tick, task, identifier), identifier))
        flow = settle(colony.queue[task], new, len(available))
        served = available[:flow.completed]
        completed.update(served)
        serviced.append(served)
        flows.append(flow._asdict())
        colony.queue[task] = flow.closing
    for identifier in completed:
        workers[identifier].last_effort = tick

    observations = [{
        "worker": identifier,
        "pre_action": asdict(views[identifier]),
        "decision": asdict(decisions[identifier]),
        "cost": {
            "effort": int(identifier in completed),
            "inspection": int(decisions[identifier].action == "inspect"),
            "switch_delay_ticks": (
                config["switch_latency_ticks"] if decisions[identifier].action == "switch" else 0
            ),
        },
    } for identifier in sorted(workers)]
    public = {"tick": tick, "events": observations}
    private = {"tick": tick, "flow": flows, "serviced": serviced}
    return public, private


def _timeline(
    colony: Colony, seed: int, ticks: range, policy: str, config: dict,
) -> tuple[list[dict], list[dict]]:
    public, private = [], []
    for tick in ticks:
        observed, truth = step(colony, seed, tick, policy, config)
        public.append(observed)
        private.append(truth)
    return public, private


def _episode(seed: int, policy: str, config: dict) -> tuple[dict, dict]:
    colony = initial(config)
    cut = config["baseline_ticks"]
    future = range(cut, cut + config["followup_ticks"])
    baseline, truth_baseline = _timeline(colony, seed, range(cut), policy, config)
    baseline_hash = fingerprint(encode(baseline))
    inactive = {
        identifier for identifier, worker in colony.workers.items()
        if worker.last_effort is None or worker.last_effort < cut - config["inactivity_window_ticks"]
    }
    active = set(colony.workers) - inactive
    public_arms = []
    audit_arms = []
    for index, category in enumerate(ARMS):
        candidates = {"active": active, "inactive": inactive, "sham": set()}[category]
        removal_count = 0 if category == "sham" else config["removal_count"]
        if len(candidates) < removal_count:
            public_arms.append({
                "fork": index, "baseline_sha256": baseline_hash, "ticks": [], "terminal": "unavailable",
            })
            audit_arms.append({
                "fork": index, "arm": category, "ticks": [], "terminal": {
                    "status": "unavailable", "reason": "insufficient_eligible_workers",
                    "eligible_workers": len(candidates), "required_workers": removal_count,
                },
            })
            continue
        branch = deepcopy(colony)
        ranked = sorted(candidates, key=lambda worker: (draw(seed, "removal", worker), worker))
        removed = ranked[:removal_count]
        for identifier in removed:
            del branch.workers[identifier]
        public, audit = _timeline(branch, seed, future, policy, config)
        public_arms.append({
            "fork": index, "baseline_sha256": baseline_hash, "ticks": public, "terminal": "horizon",
        })
        audit_arms.append({
            "fork": index, "arm": category, "removed": removed,
            "surviving_inactive": sorted(inactive - set(removed)), "ticks": audit,
            "terminal": {"survivors": len(branch.workers), "pending": branch.queue},
        })
    return (
        {"policy": policy, "baseline": baseline, "forks": public_arms},
        {"policy": policy, "baseline": truth_baseline, "forks": audit_arms},
    )


def simulate(path: Path, seed: int, execution: dict | None = None) -> tuple[dict, dict]:
    config, config_hash, model_hash = load(path)
    pairs = [_episode(seed, policy, config) for policy in POLICIES]
    public = {
        "schema": "gnn-ant-labor/public-v1", "config_sha256": config_hash,
        "model_sha256": model_hash, "seed": seed, "time_unit": "tick",
        "work_unit": "task", "effort_unit": "completed task per worker",
        "runs": [observed for observed, _ in pairs],
    }
    private = {
        "schema": "gnn-ant-labor/evaluator-v1", "public_sha256": fingerprint(encode(public)),
        "config": config, "runs": [truth for _, truth in pairs],
    }
    public["execution"] = execution or {}
    return public, private
