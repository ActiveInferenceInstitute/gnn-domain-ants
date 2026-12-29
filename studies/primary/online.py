"""One reserve placement per condition and tick."""

from math import log

POLICY_PARAMETERS = ()


def decide(view, p, arm):
    evidence = sum(
        (1 if label == 1 else -1)
        * (log(accuracy / (1 - accuracy)) if arm == "calibrated_marks" else 1)
        for label, accuracy in view["marks"]
    )
    return int(evidence > 0) if abs(evidence) > 1e-12 else view["previous"]


def play(world, p, arm, choose):
    # Advance all conditions together so no later tick can precede a current call.
    assignments = [[] for _ in world["conditions"]]
    for tick in range(p["ticks"]):
        for condition, case in enumerate(world["conditions"]):
            history = assignments[condition]
            choice = choose(
                dict(
                    tick=tick,
                    marks=[[label, accuracy] for label, accuracy in case["marks"][tick]],
                    reserve_capacity=case["reserve_capacity"][tick],
                    active_capacity=list(case["active_capacity"][tick]),
                    previous=history[-1] if history else 0,
                ),
                condition=condition,
            )
            if type(choice) is not int or choice not in (0, 1):
                raise ValueError("invalid reserve assignment")
            history.append(choice)
    return dict(reserve_assignment=assignments)
