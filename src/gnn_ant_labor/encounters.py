"""Zone-local noisy contacts, their reporting provenance and fusion."""

from dataclasses import dataclass

from .demand import draw


@dataclass(frozen=True, slots=True)
class Encounter:
    lineage: int
    recent_effort: bool


def contacts(
    seed: int,
    tick: int,
    observer: int,
    peers: dict[int, bool],
    inspected: bool,
    encounter_rate: float,
    repeat_probability: float,
) -> tuple[Encounter, ...]:
    candidates = sorted(identifier for identifier in peers if identifier != observer)
    if not candidates:
        return ()
    reports = []
    for slot in range(4 if inspected else 2):
        if draw(seed, "contact", tick, observer, slot) >= encounter_rate:
            continue
        if reports and draw(seed, "repetition", tick, observer, slot) < repeat_probability:
            reports.append(reports[-1])
            continue
        index = int(draw(seed, "contact-peer", tick, observer, slot) * len(candidates))
        source = candidates[index]
        reports.append(Encounter(source, peers[source]))
    return tuple(reports)


PRIOR_HIGH = 0.2
CUE_LIKELIHOOD_RATIO = {None: 1.0, 0: 0.25, 1: 2.0, 2: 4.0, 3: 8.0}
ENCOUNTER_LIKELIHOOD_RATIO = {False: 1.5, True: 2 / 3}


def demand_posterior(cue: int | None, reports: tuple[Encounter, ...]) -> float:
    """Odds update using one report per worker lineage within a single tick."""
    odds = PRIOR_HIGH / (1 - PRIOR_HIGH) * CUE_LIKELIHOOD_RATIO[cue]
    distinct = {report.lineage: report.recent_effort for report in reports}
    if any(distinct[report.lineage] != report.recent_effort for report in reports):
        raise ValueError("One lineage cannot report conflicting effort in one tick")
    for lineage in sorted(distinct):
        odds *= ENCOUNTER_LIKELIHOOD_RATIO[distinct[lineage]]
    return odds / (1 + odds)
