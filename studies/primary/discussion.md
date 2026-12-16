## Encounter frequency and mark reliability during reserve activation

Encounter rate can inform task allocation in harvester ants [@gordon1999encounter]. Removal experiments also show that inactive workers can replace active workers [@charbonneau2017reserve]. We ask whether the reliability of encounter marks predicts useful reserve deployment after worker removal when encounter frequency varies independently. The original colony simulation addresses evidence copied from a common source. Here each opportunity can generate at most one independent mark, allowing the reliability question to be examined without duplicate evidence.

At each tick, one of two tasks receives three units of work and the other receives one. A symmetric two-state chain governs the identity of the busier task. Each detected contact emits a binary mark through either a strong or a weak channel. The colony observes the emitted marks, their channel calibrations and local service capacity. It has no direct observation of the arrival state or future work. With mark $m_j$ and correct-label probability $a_j$, the calibrated assignment sends the reserve to the task favored by the sign of

$$
\sum_j (2m_j-1)\log\frac{a_j}{1-a_j}.

$$

The comparator gives each mark one vote. Both retain the previous assignment at a tie. Unfinished work carries forward after service, and switching carries a fixed charge.

Each simulated demand history supplies a fully crossed sparse or dense contact process, a cleaner or noisier weak channel, and an active-removal or sham checkpoint. The eight cells use matched opportunity draws. The primary score averages backlog plus deployment cost across cells and ticks. Early recovery averages backlog over four ticks starting at the checkpoint. We predict the largest calibration benefit when meaningful strong marks coexist with abundant weak marks near chance and service deficits make incorrect deployment costly. Very sparse encounters can leave both rules without enough evidence.

The model assumes calibrated channel classes and pools the reserve's action into one assignment. Validation would combine individual encounter records with the archived worker-removal trajectories [@charbonneau2018data]. Independent annotations would distinguish mark type and subsequent task activity, with repeat contacts clustered by worker pair. Calibration would use separate colonies from the evaluation set. A blinded scorer would compare task-specific recovery after sham and active removal while reporting contact-rate strata and uncertainty in channel reliability.
