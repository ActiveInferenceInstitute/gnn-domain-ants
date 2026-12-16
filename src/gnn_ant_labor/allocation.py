"""Policies acting on a closed worker-local observation schema."""

from dataclasses import dataclass

from .demand import NEST
from .encounters import Encounter, demand_posterior

POLICIES = ("threshold", "age", "inferred")
ACTIONS = ("wait", "inspect", "switch", "persist")
INSPECT_AT = 0.30
SWITCH_AT = 0.65


@dataclass(frozen=True, slots=True)
class View:
    zone: int
    cue_task: int
    queue_cue: int | None
    encounters: tuple[Encounter, ...]
    idle_ticks: int
    inspected: bool
    travel_remaining: int
    preferred_task: int
    age_trigger: int


@dataclass(frozen=True, slots=True)
class Decision:
    action: str
    task: int | None = None


def choose(policy: str, view: View, threshold: int) -> Decision:
    if policy not in POLICIES:
        raise ValueError(f"Unknown policy: {policy}")
    if view.travel_remaining:
        return Decision("wait")
    if view.zone != NEST:
        return Decision("persist", view.zone)
    if policy == "age":
        if view.idle_ticks >= view.age_trigger:
            return Decision("switch", view.preferred_task)
        return Decision("wait")
    if view.queue_cue is None or view.queue_cue == 0:
        return Decision("wait")
    if policy == "threshold":
        if view.queue_cue >= threshold:
            return Decision("switch", view.cue_task)
        return Decision("wait")
    posterior = demand_posterior(view.queue_cue, view.encounters)
    if posterior >= SWITCH_AT:
        return Decision("switch", view.cue_task)
    if posterior >= INSPECT_AT and not view.inspected:
        return Decision("inspect")
    return Decision("wait")
