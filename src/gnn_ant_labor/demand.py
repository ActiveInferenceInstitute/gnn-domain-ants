"""Exogenous arrivals and exact conservation at two unit-service queues."""

from hashlib import sha256
from typing import NamedTuple

TASKS = ("brood", "food")
ZONES = (*TASKS, "nest")
NEST = len(TASKS)


def draw(seed: int, stream: str, *coordinates: int) -> float:
    """A counter-addressed uniform independent of arm and policy execution order."""
    message = ":".join(map(str, (seed, stream, *coordinates))).encode()
    value = int.from_bytes(sha256(message).digest()[:8], "big") >> 11
    return value / (1 << 53)


def arrivals(
    seed: int, tick: int, base: list[int], trials: int, probabilities: list[float],
) -> tuple[int, ...]:
    return tuple(
        start + sum(
            draw(seed, "arrival", tick, task, trial) < probabilities[task]
            for trial in range(trials)
        )
        for task, start in enumerate(base)
    )


class Flow(NamedTuple):
    opening: int
    arrivals: int
    completed: int
    closing: int


def settle(opening: int, arrivals: int, capacity: int) -> Flow:
    if min(opening, arrivals, capacity) < 0:
        raise ValueError("Queue components must be nonnegative")
    available = opening + arrivals
    completed = min(available, capacity)
    return Flow(opening, arrivals, completed, available - completed)
