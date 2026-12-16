# Developer guide

[Project entry](../README.md) · [Codex handoff](HANDOFF.md) · [Working agreement](../AGENTS.md) · [Program standards](https://github.com/ActiveInferenceInstitute/gnn-research/blob/main/STANDARDS.md)

Run the offline gate with `sh run.sh` on Python 3.12 or later. Use `uv run --frozen --offline python -m unittest discover -s tests` for a locked environment. No credentials, network or sibling clone are required. The initial scope is an offline research control. No public release or independent replication has been certified.

The default gate also executes the matched reserve-labor experiment and checks independent replay. Use the [root quickstart](../README.md) to write one public trace and its separate evaluator trace. The [methods](methods.md) define the exact event order, policy inputs, derived endpoints and units. Raw queue flow, removal labels and reserve cohort membership are held in the evaluator trace.

## Reproduction and publication

[Study methods](methods.md) · [Paper and build instructions](manuscript/README.md) · [Release checklist](release.md) · [Pilot data](../evidence/pilot.json) · [Change log](../CHANGELOG.md)
