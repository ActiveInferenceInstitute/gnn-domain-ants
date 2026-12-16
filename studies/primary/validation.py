"""An independent demand process and task-level flow ledger."""
from random import Random
from statistics import fmean


def generate(seed, p):
    # Separate streams preserve the same opportunity and task under every intervention.
    state, hits, kinds, errors = (Random(f"queue/{i}/{seed}") for i in range(4))
    n = p["ticks"]
    demand = [int(state.random() < .5)]
    for _ in range(n - 1):
        demand.append(demand[-1] ^ int(state.random() >= p["persistence"]))
    cells = []
    for i in range(8):
        cells.append(dict(marks=[[] for _ in demand],
                          reserve_capacity=[1 + int(t >= p["checkpoint"]) for t in range(n)],
                          active_capacity=[[3 - (p["removal"] if i & 1 and t >= p["checkpoint"] else 0)] * 2
                                           for t in range(n)]))
    for t, task in enumerate(demand):
        for _ in range(p["contacts"]):
            u, strong, e = hits.random(), kinds.random() < .28, errors.random()
            for i, case in enumerate(cells):
                if u < p["dense" if i & 4 else "sparse"]:
                    a = p["strong"] if strong else p["weak_noisy" if i & 2 else "weak_clean"]
                    case["marks"][t].append([task ^ int(e >= a), a])
    return dict(task_demand=demand, conditions=cells)


def score(world, decision, p):
    # Reflect cumulative net input at its running minimum (discrete Lindley map).
    backlog, early, moves = [], [], 0
    for cell, actions in zip(world["conditions"], decision["reserve_assignment"], strict=True):
        n = len(actions)
        if n != len(world["task_demand"]) or set(actions) - {0, 1}:
            raise ValueError("invalid assignment")
        moves += sum(a != b for a, b in zip([0] + actions, actions))
        all_work = [0] * n
        for q in (0, 1):
            net = floor = 0
            for t, busy in enumerate(world["task_demand"]):
                capacity = cell["active_capacity"][t][q] + (actions[t] == q) * cell["reserve_capacity"][t]
                net += 1 + 2 * (q == busy) - capacity
                floor = min(floor, net)
                all_work[t] += net - floor
        backlog.extend(all_work)
        early.extend(all_work[p["checkpoint"]:p["checkpoint"] + 4])
    loss = fmean(backlog) + p["deployment_cost"] * moves / len(backlog)
    return dict(score=loss, recovery=fmean(early) if early else loss,
                backlog=fmean(backlog), switch_rate=moves / len(backlog))


def diagnostics(op):
    p = op.SPEC["parameters"]
    result = {}
    for weak in (.5, .73):
        for removed in (0, 2, 3):
            q = p | dict(weak_clean=weak, weak_noisy=weak, removal=removed)
            gains = []
            for seed in range(10000, 10032):
                w = generate(seed, q)
                obs = op.observe(w, q)
                histories = [op.decide(obs, q, op.SPEC[arm])["reserve_assignment"]
                             for arm in ("baseline", "proposal")]
                # Select only the active intervention and average the two contact rates.
                sub = dict(w, conditions=w["conditions"][1::4])
                a, b = (score(sub, dict(reserve_assignment=h[1::4]), q)["recovery"] for h in histories)
                gains.append(a - b)
            result[f"early_gain_weak{int(weak*100)}_removed{removed}"] = fmean(gains)
    if result["early_gain_weak50_removed0"] or result["early_gain_weak73_removed0"]:
        raise ArithmeticError("sham service must clear all work")
    return result
