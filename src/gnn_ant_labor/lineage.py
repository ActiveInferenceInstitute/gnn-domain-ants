"""Ablate the treatment of lineage within the same local decision interface."""

from dataclasses import replace

from .allocation import Decision, View, choose
from .encounters import Encounter


def select(rule: str, view: View, threshold: int) -> Decision:
    """Change only the source information supplied to the inferred policy."""
    if rule == "packets":
        # Assign a synthetic source per message, including duplicates.
        sightings = tuple(Encounter(i, item.recent_effort) for i, item in enumerate(view.encounters))
        view = replace(view, encounters=sightings)
    elif rule == "cue":
        view = replace(view, encounters=())
    elif rule != "unique":
        raise ValueError(f"Unknown lineage treatment {rule}")
    return choose("inferred", view, threshold)
