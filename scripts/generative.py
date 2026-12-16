"""Two-task colony model with demand, worker movement and copied marks."""

from collections import defaultdict
from math import prod

from gnn_research.probability import posterior
from gnn_research.runtime import rng


SPEC = {
    "question": "Does tracing the source of task marks improve reallocation after removing active workers?",
    "finding": "Paired queue and movement cost with identical contacts and common removal",
    "limitation": "Synthetic task demands and sensor lineage have not been calibrated to individual ants.",
    "unit": "simulation credits per colony",
    "baseline": "packets",
    "proposal": "lineage",
    "direction": "min",
    "development": "moderate_duplication",
    "heldout": "persistent_task_bursts",
    "roles": {"demand": "HiddenState", "mark": "Observation", "cue": "Observation", "movement": "Action"},
    "parameters": {"horizon": 28, "checkpoint": 7, "low_arrival": 0.18, "high_arrival": 0.69,
                   "mark_accuracy": 0.80, "moving_cost": 0.65, "active_cost": 0.22},
}

T = SPEC["parameters"]["horizon"]
CHECKPOINT = SPEC["parameters"]["checkpoint"]
ARRIVALS = (SPEC["parameters"]["low_arrival"], SPEC["parameters"]["high_arrival"])
ACCURACY = SPEC["parameters"]["mark_accuracy"]
MOVE_COST = SPEC["parameters"]["moving_cost"]
ACTIVE_COST = SPEC["parameters"]["active_cost"]
POOL = 2
RULES = ("frequency", "packets", "lineage", "shuffled", "lineage_sham")
SCENARIOS = {
    "moderate_duplication": (0.16, 0.77, 0.48, 0.80),
    "persistent_task_bursts": (0.13, 0.88, 0.82, 0.74),
}


def inferred_high(prior, rows, accuracy=ACCURACY, unique=True):
    if unique:
        rows = tuple(dict(rows).items())
    likelihood_high = prod(accuracy if label else 1 - accuracy for _, label in rows)
    likelihood_low = prod(1 - accuracy if label else accuracy for _, label in rows)
    return posterior((1 - prior, prior), (likelihood_low, likelihood_high))[1]


def service_queue(queue, arriving, capacity):
    served = min(queue + arriving, capacity)
    return queue + arriving - served, served


def shuffle_marks(seed, marks):
    """Preserve every task, packet count and lineage multiplicity exactly."""
    groups = defaultdict(list)
    mapped = [list(row) for row in marks]
    for t, row in enumerate(marks):
        if t >= CHECKPOINT:
            for i, (task, _, label, copies) in enumerate(row):
                groups[task, copies].append((t, i, label))
    for group, entries in groups.items():
        labels = [entry[2] for entry in entries]
        rng(seed, "shuffle-mark", *group).shuffle(labels)
        for (t, i, _), label in zip(entries, labels):
            task, lineage, _, copies = mapped[t][i]
            mapped[t][i] = (task, lineage, label, copies)
    return mapped


def packets(rows):
    return tuple((task, lineage, label) for task, lineage, label, copies in rows for _ in range(copies))


def make_world(seed, scenario):
    on, stay, duplication, reliability = SCENARIOS[scenario]
    skills = [(2, 1), (2, 1), (1, 2), (1, 2), (2, 0), (0, 2), (1, 1), (1, 1)]
    if scenario == "persistent_task_bursts":
        skills[1] = (1, 1)
        skills[3] = (1, 1)
    initial = (0, 0, 1, 1, POOL, POOL, POOL, POOL)
    among_active = [i for i, position in enumerate(initial) if position != POOL]
    removals = tuple(sorted(rng(seed, "remove-active").sample(among_active, 2)))
    high = [False, False]
    states, work, marks, noise, ready = [], [], [], [], []
    for t in range(T):
        new_work = []
        row = []
        for task in range(2):
            high[task] = rng(seed, "task-pressure", t, task).random() < (stay if high[task] else on)
            draw = rng(seed, "task-arrivals", t, task)
            new_work.append(sum(draw.random() < ARRIVALS[high[task]] for _ in range(5)))
            contacts = 1 + int(rng(seed, "contact-count", t, task).random() < 0.48)
            for i in range(contacts):
                address = (t, task, i)
                label = high[task] == (rng(seed, "mark", *address).random() < reliability)
                count = 1 + 2 * int(rng(seed, "copies", *address).random() < duplication)
                row.append((task, t * 4 + task * 2 + i, label, count))
        states.append(tuple(high))
        work.append(new_work)
        marks.append(tuple(row))
        noise.append(tuple(rng(seed, "queue-sensor", t, task).choice((-1, 0, 0, 1)) for task in range(2)))
        ready.append(tuple(rng(seed, "worker-ready", t, i).random() < 0.88 for i in range(len(skills))))
    return {"states": states, "work": work, "marks": marks, "shuffled": shuffle_marks(seed, marks),
            "noise": noise, "ready": ready, "skills": skills, "initial": initial, "removed": removals}


def reassign(positions, skills, cue, beliefs):
    """Return no move or one reversible move using only the public description."""
    estimated = [q + 5 * (ARRIVALS[0] + p * (ARRIVALS[1] - ARRIVALS[0])) for q, p in zip(cue, beliefs)]
    capacity = [sum(0.88 * skills[i][task] for i, place in enumerate(positions) if place == task)
                for task in range(2)]

    def loss(available, count):
        return sum(max(0, needed - have) for needed, have in zip(estimated, available)) + 0.38 * count

    active = sum(position in (0, 1) for position in positions)
    best = (loss(capacity, active), None)
    for i, start in enumerate(positions):
        if start == -1:
            continue
        for stop in range(3):
            if start == stop:
                continue
            changed = capacity[:]
            if start != POOL:
                changed[start] -= 0.88 * skills[i][start]
            if stop != POOL:
                changed[stop] += 0.88 * skills[i][stop]
            candidate = loss(changed, active + int(stop != POOL) - int(start != POOL)) + 0.18
            if candidate + 1e-9 < best[0]:
                best = (candidate, (i, stop))
    return best[1]


def run_policy(exogenous, rule):
    positions = list(exogenous["initial"])
    skills = exogenous["skills"]
    queues = [0, 0]
    belief = [0.0, 0.0]
    trace = []
    outcome = {"arrival": 0, "served": 0, "queue_area": 0, "moves": 0, "active": 0,
               "recovery_t": None, "task_returns": 0}
    pre_service = []
    past_service = []
    checkpoint_queue = None
    brier = 0.0
    for t in range(T):
        if t == CHECKPOINT:
            checkpoint_queue = tuple(queues)
            if rule != "lineage_sham":
                for i in exogenous["removed"]:
                    positions[i] = -1
        source = exogenous["shuffled"] if rule == "shuffled" else exogenous["marks"]
        messages = packets(source[t])
        cue = tuple(max(0, q + n) for q, n in zip(queues, exogenous["noise"][t]))
        if t >= CHECKPOINT:
            for task in range(2):
                prediction = 0.16 * (1 - belief[task]) + 0.77 * belief[task]
                labels = tuple((lineage, label) for destination, lineage, label in messages
                               if destination == task and rule != "frequency")
                belief[task] = inferred_high(prediction, labels, unique=rule != "packets")
                brier += (belief[task] - exogenous["states"][t][task]) ** 2
        else:
            belief = [0.42, 0.42]
        view = {"t": t, "cue": cue, "packets": messages, "belief": tuple(belief), "workers": tuple(positions)}
        move = reassign(positions, skills, cue, belief) if t >= CHECKPOINT else None
        capacity = [sum(skills[i][task] for i, place in enumerate(positions)
                        if place == task and exogenous["ready"][t][i] and (move is None or move[0] != i))
                    for task in range(2)]
        done = 0
        for task in range(2):
            queues[task], served = service_queue(queues[task], exogenous["work"][t][task], capacity[task])
            done += served
        if t < CHECKPOINT:
            pre_service.append(done)
        else:
            outcome["arrival"] += sum(exogenous["work"][t])
            outcome["served"] += done
            outcome["queue_area"] += sum(queues)
            outcome["active"] += sum(p in (0, 1) for p in positions)
            if move is not None:
                outcome["moves"] += 1
                outcome["task_returns"] += int(move[1] == POOL)
            past_service.append(done)
            if len(past_service) >= 3 and outcome["recovery_t"] is None:
                if sum(past_service[-3:]) / 3 >= 0.8 * sum(pre_service[-3:]) / 3:
                    outcome["recovery_t"] = t - CHECKPOINT + 1
        if move is not None:
            positions[move[0]] = move[1]
        if t >= CHECKPOINT:
            trace.append({**view, "move": move})
    outcome["queue_checkpoint"] = sum(checkpoint_queue)
    outcome["queue_final"] = sum(queues)
    outcome["positions_final"] = tuple(positions)
    assert outcome["queue_checkpoint"] + outcome["arrival"] == outcome["served"] + outcome["queue_final"]
    score = outcome["queue_area"] + MOVE_COST * outcome["moves"] + ACTIVE_COST * outcome["active"]
    return score, brier / (2 * (T - CHECKPOINT)), trace, outcome


def world(seed, scenario):
    exogenous = make_world(seed, scenario)
    runs = {rule: run_policy(exogenous, rule) for rule in RULES}
    return {
        "scores": {rule: run[0] for rule, run in runs.items()},
        "recovery": {rule: run[1] for rule, run in runs.items()},
        "public": {rule: run[2] for rule, run in runs.items()},
        "truth": {"states": exogenous["states"], "work": exogenous["work"],
                  "removed": exogenous["removed"], "outcomes": {rule: run[3] for rule, run in runs.items()}},
    }


def microcase():
    duplicate = ((19, True), (19, True), (19, True))
    return {"copied_high": inferred_high(0.5, duplicate), "queue_after_service": service_queue(3, 4, 5)[0]}
