"""Matched factorial reserve activation with independently varied contact channels."""

from itertools import product
from math import log
from random import Random
from statistics import mean

SPEC = dict(
    name="Encounter quality and reserve activation",
    question="Does calibrating contact marks improve reserve activation across encounter rates and worker removals?",
    unit="task ticks plus deployment cost per tick",
    direction="min",
    baseline="equal_marks",
    proposal="calibrated_marks",
    latent="task_demand",
    observation="encounter_marks",
    action="reserve_assignment",
    mechanism="Weight origin marks by channel-specific log likelihood instead of counting them equally.",
    stress="Cross encounter rate, precision of weak marks and active removal on shared demand draws.",
    recovery="Mean backlog over the first four ticks from the removal or sham checkpoint.",
    limitation="Two task queues, a pooled reserve and known channel calibration idealize individual behavior.",
    parameters=dict(ticks=24, checkpoint=7, persistence=0.81, contacts=12,
                    sparse=0.28, dense=0.82, strong=0.85, weak_clean=0.73,
                    weak_noisy=0.51, removal=2, deployment_cost=0.18),
    settings=dict(development=dict(sparse=0.40, weak_noisy=0.57),
                  mechanism=dict(sparse=0.28, weak_noisy=0.51),
                  stress=dict(sparse=0.15, weak_noisy=0.50, removal=3)),
)


def generate(seed, p):
    rng = Random(seed)
    demand, draws = [], []
    priority = rng.randrange(2)
    for tick in range(p["ticks"]):
        if rng.random() > p["persistence"]:
            priority = 1 - priority
        demand.append(priority)
        draws.append([(rng.random(), rng.random(), rng.random()) for _ in range(p["contacts"])])
    conditions = []
    for rate, weak, removal in product((p["sparse"], p["dense"]),
                                       (p["weak_clean"], p["weak_noisy"]),
                                       (0, p["removal"])):
        marks, available, capacities = [], [], []
        for tick, opportunities in enumerate(draws):
            row = []
            for detect, channel, fidelity in opportunities:
                if detect < rate:
                    accuracy = p["strong"] if channel < 0.28 else weak
                    label = demand[tick] if fidelity < accuracy else 1 - demand[tick]
                    row.append([label, accuracy])
            marks.append(row)
            available.append(1 if tick < p["checkpoint"] else 2)
            capacities.append([3 - removal, 3 - removal] if tick >= p["checkpoint"] else [3, 3])
        conditions.append(dict(marks=marks, reserve_capacity=available, active_capacity=capacities))
    return dict(task_demand=demand, conditions=conditions)


def observe(world, p):
    # The local pool can measure its available capacity and each visible mark's channel.
    return {"conditions": [{key: case[key] for key in ("marks", "reserve_capacity", "active_capacity")}
                           for case in world["conditions"]]}


def decide(obs, p, arm):
    assignments = []
    for case in obs["conditions"]:
        history = []
        previous = 0
        for marks in case["marks"]:
            evidence = sum((1 if label == 1 else -1) *
                           (log(accuracy / (1 - accuracy)) if arm == "calibrated_marks" else 1)
                           for label, accuracy in marks)
            # A tie retains the previous placement rather than demanding an extra move.
            if abs(evidence) > 1e-12:
                previous = int(evidence > 0)
            history.append(previous)
        assignments.append(history)
    return {"reserve_assignment": assignments}


def score(world, decision, p):
    burdens, early = [], []
    checkpoint = p["checkpoint"]
    for case, actions in zip(world["conditions"], decision["reserve_assignment"], strict=True):
        queue = [0, 0]
        prior = 0
        for tick, (priority, assignment) in enumerate(zip(world["task_demand"], actions, strict=True)):
            for task in (0, 1):
                arrivals = 3 if task == priority else 1
                service = case["active_capacity"][tick][task]
                if task == assignment:
                    service += case["reserve_capacity"][tick]
                queue[task] = max(0, queue[task] + arrivals - service)
            backlog = sum(queue)
            burdens.append(backlog + p["deployment_cost"] * (assignment != prior))
            if checkpoint <= tick < checkpoint + 4:
                early.append(backlog)
            prior = assignment
    return dict(score=mean(burdens), recovery=mean(early or burdens))
