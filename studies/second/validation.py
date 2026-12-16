"""Closed-form impulse response of a sentinel trail and route-level opportunity loss."""
from random import Random
from statistics import fmean


def generate(seed, p):
    fav = Random(f"side/{seed}").getrandbits(1)
    noise = [Random(f"probe/{i}/{seed}") for i in range(2)]
    start, width = p["disruption"], p["duration"]
    rates, signals = [], []
    for t in range(p["ticks"]):
        elapsed = max(0, t - start)
        depression = p["obstruction"] * (1 - p["retention"] ** min(elapsed, width))
        depression *= p["retention"] ** max(0, elapsed - width)
        prior = [p["alternative"]] * 2
        prior[fav] = p["advantaged"] - depression
        rate = [p["alternative"]] * 2
        rate[fav] = p["advantaged"] - p["obstruction"] * (start <= t < start + width)
        reports = [r + (2 * noise[i].random() - 1) * p["probe_noise"] for i, r in enumerate(rate)]
        signals.append(dict(trail=prior, probes=reports))
        rates.append(rate)
    return dict(route_signals=signals, route_yield=rates)


def score(world, decision, p):
    losses = []
    for (left, right), party in zip(world["route_yield"], decision["forager_allocation"], strict=True):
        if len(party) != 2 or sum(party) != p["foragers"] or min(party) < 0:
            raise ValueError("invalid cohort")
        losses.append(abs(left - right) * party[int(left > right)])
    t = p["disruption"]
    return dict(score=fmean(losses), recovery=fmean(losses[t:t+6] or losses),
                costly_fraction=fmean(x > 0 for x in losses))


def diagnostics(op):
    p = op.SPEC["parameters"]
    result = {}
    for r in (.68, .93):
        for drop in (0, .45, .54):
            q = p | dict(retention=r, obstruction=drop)
            gains = []
            for seed in range(10000, 10032):
                w = generate(seed, q)
                obs = op.observe(w, q)
                a, b = [score(w, op.decide(obs, q, op.SPEC[k]), q)["recovery"]
                        for k in ("baseline", "proposal")]
                gains.append(a - b)
            result[f"six_tick_gain_retention{round(100*r)}_drop{round(100*drop)}"] = fmean(gains)
    return result
