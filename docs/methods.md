# Methods for the matched reserve-labor simulation

The fixture places 24 simulated workers in brood, food and nest zones, eight per zone. Each of the two service stations has a queue. Nest workers receive a cue from one station at a time as if they sampled the corresponding local entrance. The cue is capped at three waiting tasks and can be missing. Workers in a service zone sample that station's cue. Arrival counts and queues are evaluator state. A worker sees individual contacts in its own zone, a summary of time since its own last completed task, its transit status and a local inspection flag. Contacts carry lineage IDs scoped to the tick. Those IDs identify source workers, so repeated packets about the same worker do not provide independent evidence. A missing report carries no update.

## Clock, decisions and intervention

At each tick the simulator resolves switch timers reaching zero, builds views from the same pre-action snapshot, selects actions, then settles task queues with new arrivals and persists. A service worker completing a task supplies one work unit and incurs one effort unit. An inspection takes the current action and increases the maximum contact opportunities on the next tick. A switch in the nest commits a destination and costs two ticks before the worker can serve there. Completing useful work, rather than switching alone, defines activation. Service-zone workers persist for the remainder of the scenario.

After 40 baseline ticks, the evaluator copies the full colony and retains the public baseline digest. A worker is inactive if it completed no tasks in the preceding eight ticks. Each policy forks the same baseline into active removal, inactive removal, and sham. Four workers are removed from the eligible pool in each removal condition. Removal ranking uses seed-keyed priorities stable across conditions and policies. Removal deletes workers before the first follow-up observation and is permanent. Each feasible arm then runs for 80 ticks. If a removal pool is smaller than the requested count, that arm remains in the trace with terminal status `unavailable` and no follow-up. Its evaluator and score record the eligible and required counts. The other arms, including sham, still run and produce scores. The scorer reconstructs eligibility directly from baseline service logs, checks unavailable records and validates every realized worker roster.

Demand arrivals use seed, tick, station and draw slot. Contact, cue, service and removal randomness have separate use-specific streams. A matched world shares exogenous random values for the same coordinates. The actual contacts and service recipients can diverge when a roster or action changes. Both queue conservation and source uniqueness are enforced. A zero-load queue produces zero completed tasks even if workers persist. Tied service and removal priorities are resolved by worker ID. The case has no policy-action sampling. Inference is invariant to packet order and replay of identical source packets within a tick. Worker identity is part of the design because it determines age thresholds and favored tasks, and its random draw addresses are stable on replay.

## Policies and scoring

All policies persist after entering a service zone and wait while in transit. Threshold switches from the nest when the observed cue reaches three. Age-only schedules a switch at a worker-specific idle-duration threshold and chooses its fixed preferred station. The inference policy starts from odds for high unmet demand, uses the capped cue and one likelihood factor per distinct peer, and may inspect or switch. It waits when the demand cue is zero or missing. A switch requires posterior at least 0.65, and inspection is permitted at posterior at least 0.30 if the preceding action was not inspection. The age-only policy is a control using an idle timer, with no measured biological ages.

Recorded outcomes include completed tasks, cumulative closing backlog in task-ticks, switching and inspection counts, first activation and number activated within the surviving initially inactive cohort. Recovery comes at the end of the first five-tick window to reach 90% of the baseline mean completed tasks per tick. The scorer stores right-censored recovery when the threshold is never met. The paper data generator uses the scorer to compute summary figures. The historical data discussed in the manuscript are reserved for a future validation study.

## Independent GNN reader check

For the source check, set `GNN` to the standalone Generalized Notation Notation checkout at `574a43ed25670d52e1e6c0a8418ab25cb2f47041`. Run `python3 -I bind.py "$GNN"` for the original v1 control and `python3 -I scripts/verify_model.py "$GNN"` for the new domain declaration. Each command authenticates the parser files against the repository pin before loading them. The domain record in `models/domain-reader.json` captures source digest, declared axes, parameter names and connection count. Parsing establishes the declared graph structure. Tests and independent calculations separately exercise the executable semantics.

## Contact information after a common baseline

The [source-counting study](../scripts/model_study.py) runs one threshold baseline per seed and holds it fixed when changing the treatment of contact reports. Its [decision adapter](../src/gnn_ant_labor/lineage.py) retains source IDs, assigns one distinct ID per packet or removes all reports. The simulator exposes the same local view to each adapter. Independent flow checks run on each trajectory. The no-contact test requires the three decision rules to produce identical traces in both arms.

A generic binary filter with identity transition, a prior conditioned on queue cue two, and quiet-report emissions 0.6 and 0.4 recovers the local odds update. The parameters realize a likelihood model mathematically. They do not describe observed event frequencies. A busy nest peer is impossible in this simulation because only station workers serve, movement is one-way and contacts stay inside zones. Count nest reports before changing their source IDs to expose this discrepancy. The record retains packet totals, which include duplicate contacts and shared randomness across arms.

## Optional sensing and the domain experiment

High encounter rates carry information about unmet work. The signal alone cannot label an inactive worker or predict the queue after removal. The reference emission channel is offered once on either side of its state transition. Each observation has an illustrative base fee of 0.05 nats. A skipped read leaves the belief unchanged at that instant.

[The model](../models/acquisition.gnn.md) extends the [frozen control](../models/reference.gnn.md). Its reader receipt records the graph variables and edges. [The executable solver](../scripts/acquisition.py) evaluates all 6 deterministic policies, including schedules that ignore the first outcome. It checks the optimum against a separate recursion. The input prior and observation parameters come from the source-bound reference record. Each loss combines terminal log loss and read fees in nats. A positive saving measures the value of waiting for information before committing to a second purchase.

| Multiplier | Early fee | Late fee | Fixed loss | Conditional loss | Saving |
|---:|---:|---:|---:|---:|---:|
| 0 | 0.0000 | 0.0000 | 0.474581 | 0.474581 | 0.000000 |
| 0.5 | 0.0250 | 0.0250 | 0.524581 | 0.524581 | 0.000000 |
| 1 | 0.0500 | 0.0500 | 0.574246 | 0.574246 | 0.000000 |
| 2 | 0.1000 | 0.1000 | 0.624246 | 0.624246 | 0.000000 |
| 4 | 0.2000 | 0.2000 | 0.689270 | 0.689270 | 0.000000 |
| 8 | 0.4000 | 0.4000 | 0.689270 | 0.689270 | 0.000000 |

At the base fees the best fixed schedule scored 0.574246 nats and the conditional rule scored 0.574246 nats. No grid point gave a measurable reduction from conditioning the last purchase on the first outcome. The [branch probabilities and latent-path scores](../evidence/acquisition.json) are reproducible with `python3 scripts/acquisition.py`. Check the regression against the v1 likelihoods in [the reduction test](../tests/test_acquisition.py). The model comparison uses exact enumeration, so the fee grid has no sampling error. Its conclusions depend on the stated channels and prices.
