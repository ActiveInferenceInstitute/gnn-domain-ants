"""Trail and private inspection policies exposed to a physical route disruption."""

from random import Random
from statistics import mean

SPEC = dict(
    name="Trail allocation after route disruption",
    question="Can fresh inspections reduce the cost of following persistent trails when a route deteriorates?",
    unit="resource units foregone per tick",
    direction="min",
    baseline="trail_following",
    proposal="inspection_blend",
    latent="route_yield",
    observation="route_signals",
    action="forager_allocation",
    mechanism="Blend persistent trail intensity with fresh private route inspections.",
    stress="A temporary obstruction lowers yield on the previously better route while pheromone persists.",
    recovery="Mean opportunity loss in the first six ticks following the obstruction.",
    limitation="Controlled trail deposition omits feedback between each policy's recruitment and pheromone.",
    parameters=dict(ticks=28, disruption=10, duration=8, foragers=5,
                    advantaged=0.88, alternative=0.59, obstruction=0.45,
                    retention=0.83, probe_noise=0.12, probe_weight=0.72),
    settings=dict(development=dict(retention=0.68, obstruction=0.37),
                  mechanism=dict(retention=0.83, obstruction=0.45),
                  stress=dict(retention=0.93, obstruction=0.54, duration=12)),
)


def generate(seed, p):
    rng = Random(seed)
    favorite = rng.randrange(2)
    trail = [p["alternative"], p["alternative"]]
    trail[favorite] = p["advantaged"]
    route_yield, signals = [], []
    for tick in range(p["ticks"]):
        rate = [p["alternative"], p["alternative"]]
        rate[favorite] = p["advantaged"]
        if p["disruption"] <= tick < p["disruption"] + p["duration"]:
            rate[favorite] -= p["obstruction"]
        probes = [value + rng.uniform(-p["probe_noise"], p["probe_noise"]) for value in rate]
        signals.append({"trail": trail, "probes": probes})
        route_yield.append(rate)
        # Standardized sentinel trips deposit only after the decision on this tick.
        trail = [p["retention"] * old + (1 - p["retention"]) * new for old, new in zip(trail, rate)]
    return dict(route_yield=route_yield, route_signals=signals)


def observe(world, p):
    return {"route_signals": world["route_signals"]}


def decide(obs, p, arm):
    weight = p["probe_weight"] if arm == "inspection_blend" else 0
    choices = []
    for signals in obs["route_signals"]:
        scores = [(1 - weight) * trail + weight * probe
                  for trail, probe in zip(signals["trail"], signals["probes"])]
        route = int(scores[1] > scores[0])
        allocation = [0, 0]
        allocation[route] = p["foragers"]
        choices.append(allocation)
    return {"forager_allocation": choices}


def score(world, decision, p):
    regret = []
    for rate, allocation in zip(world["route_yield"], decision["forager_allocation"], strict=True):
        regret.append(p["foragers"] * max(rate) - sum(x * y for x, y in zip(rate, allocation)))
    start = p["disruption"]
    return dict(score=mean(regret), recovery=mean(regret[start:start + 6] or regret))
