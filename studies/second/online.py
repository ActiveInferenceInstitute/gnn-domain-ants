"""Allocate foragers after the current trail and inspection are released."""

POLICY_PARAMETERS = ("probe_weight", "foragers")


def decide(view, p, arm):
    weight = p["probe_weight"] if arm == "inspection_blend" else 0
    scores = [
        (1 - weight) * trail + weight * probe
        for trail, probe in zip(view["trail"], view["probes"], strict=True)
    ]
    allocation = [0, 0]
    allocation[int(scores[1] > scores[0])] = p["foragers"]
    return allocation


def play(world, p, arm, choose):
    allocations = []
    for tick in range(p["ticks"]):
        signals = world["route_signals"][tick]
        choice = choose(
            dict(tick=tick, trail=list(signals["trail"]), probes=list(signals["probes"]))
        )
        if (
            len(choice) != 2
            or any(type(n) is not int or n < 0 for n in choice)
            or sum(choice) != p["foragers"]
        ):
            raise ValueError("invalid forager allocation")
        allocations.append(list(choice))
    return dict(forager_allocation=allocations)
