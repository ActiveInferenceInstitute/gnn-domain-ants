# Interpretation of the original control

Lineage improves the estimated task regime more consistently than colony cost. A move incurs a loss of immediate service, and even correct pressure estimates may leave a shortage when worker skill or readiness limits the response. In this design demand-independent contact counts make it possible to attribute the shuffle contrast to mark content at fixed frequency. In actual colonies contact counts may themselves convey information, and workers may have incomplete cues about ancestry.

The held-out worlds vary regime persistence, worker skill, duplication and mark reliability together. Colony means confound those shifts. The controller observes assignments across tasks and walks a single planned relocation each tick. A decentralized colony may respond asynchronously to local contact and activity, and the current model uses fixed skill profiles rather than learning them. The work-rate recovery window is demand-limited and starts at three ticks by definition, so waiting or low arrivals can move it even if worker response did not improve.

An empirical evaluation would use the archived removal observations for timing and pre-removal activity status [@charbonneau2018data]. To test the mark mechanism prospectively, track task entry and completion separately, retain contact direction and source IDs, and timestamp queues and work availability. Freeze recruitment predictions before post-removal observations, hold out complete colonies, and report uncertainty over colonies. Matching the archive's observed task endpoints is a separate step from measuring or manipulating mark lineage.

# Two linked experiments

The first experiment isolates a mechanism in the original problem. The second asks a distinct question with a new observation and decision model. Both use synthetic worlds. The development sample comprises 64 seeds. Two held-out settings reuse 128 new seeds, so estimates across these settings are dependent. Each contrast uses a single paired difference per world. A world containing multiple agents, events or factorial cells contributes one observation.

## Encounter frequency and mark reliability during reserve activation

Encounter rate can inform task allocation in harvester ants [@gordon1999encounter]. Removal experiments also show that inactive workers can replace active workers [@charbonneau2017reserve]. We ask whether the reliability of encounter marks predicts useful reserve deployment after worker removal when encounter frequency varies independently. The original colony simulation addresses evidence copied from a common source. Here each opportunity can generate at most one independent mark, allowing the reliability question to be examined without duplicate evidence.

At each tick, one of two tasks receives three units of work and the other receives one. A symmetric two-state chain governs the identity of the busier task. Each detected contact emits a binary mark through either a strong or a weak channel. The colony observes the emitted marks, their channel calibrations and local service capacity. It has no direct observation of the arrival state or future work. With mark $m_j$ and correct-label probability $a_j$, the calibrated assignment sends the reserve to the task favored by the sign of

$$
\sum_j (2m_j-1)\log\frac{a_j}{1-a_j}.
$$ {#eq:m5ed85cf70021}

The comparator gives each mark one vote. Both retain the previous assignment at a tie. Unfinished work carries forward after service, and switching carries a fixed charge.

Each simulated demand history supplies a fully crossed sparse or dense contact process, a cleaner or noisier weak channel, and an active-removal or sham checkpoint. The eight cells use matched opportunity draws. The primary score averages backlog plus deployment cost across cells and ticks. Early recovery averages backlog over four ticks starting at the checkpoint. We predict the largest calibration benefit when meaningful strong marks coexist with abundant weak marks near chance and service deficits make incorrect deployment costly. Very sparse encounters can leave both rules without enough evidence.

The model assumes calibrated channel classes and pools the reserve's action into one assignment. Validation would combine individual encounter records with the archived worker-removal trajectories [@charbonneau2018data]. Independent annotations would distinguish mark type and subsequent task activity, with repeat contacts clustered by worker pair. Calibration would use separate colonies from the evaluation set. A blinded scorer would compare task-specific recovery after sham and active removal while reporting contact-rate strata and uncertainty in channel reliability.

### Paired estimates

The comparator is equal marks. The proposed rule is calibrated marks. The score measures task ticks plus deployment cost per tick, with lower scores preferred. The difference subtracts the comparator from the proposed rule. The last column counts identical scores.

| Setting | Worlds | Comparator | Proposed | Difference | Paired SE | Ties |
|:---|---:|---:|---:|---:|---:|---:|
| Development | 64 | 0.6957 | 0.5922 | -0.1035 | 0.02661 | 3 |
| Mechanism | 128 | 0.9976 | 0.7249 | -0.2727 | 0.02139 | 0 |
| Stress | 128 | 6.573 | 6.529 | -0.04409 | 0.0154 | 0 |

Under stress the mean favors the proposed rule. The proposed rule improves the score in 102 stress worlds and worsens it in 26. Stored decision records differ in 128 worlds. The recovery measure is defined as follows. Mean backlog over the first four ticks from the removal or sham checkpoint. Its stress means are 2.642 for the comparator and 2.597 for the proposal.

Two task queues, a pooled reserve and known channel calibration idealize individual behavior.

## Trail-mediated allocation following an obstruction

A persistent trail can direct workers toward a consistently rewarding route. After an obstruction, the same trail can encourage continued allocation to a route whose yield has declined. This study asks whether giving current route inspections weight alongside trail intensity reduces lost collection during a temporary obstruction. It models a foraging choice between two routes, with resource yield as the outcome rather than service of an internal task queue.

One route starts with higher expected yield, with its identity randomized by seed. At a fixed checkpoint its expected yield drops temporarily, allowing the alternative to become more productive. Standardized sentinel trips deposit a signal after each tick. For route $i$, the trail observed at the following tick follows

$$
\tau_{i,t+1} = \rho\tau_{i,t}+(1-\rho)y_{i,t},
$$ {#eq:mde9f574012b1}

where $y_{i,t}$ is the route's expected resource yield and $\rho$ is the persistence of the previous trail. The policies can see the current trail and noisy inspection signals but have no access to true yield or the remaining duration of the disruption. The trail policy chooses the strongest trail. The inspection policy also weights the current noisy inspections. Both send the same fixed cohort and face the same obstruction and inspection errors.

The score is expected yield foregone relative to allocating the cohort to the more productive route each tick. The recovery score restricts this comparison to the first six ticks of the obstruction. Strong trail persistence should increase the interval during which a trail points toward the poorer route. An inspection signal should help most during that interval when the yield difference exceeds the error of an inspection. High inspection error could also cause unnecessary switching before or after the obstruction.

Standardized deposition holds trail history fixed across the comparisons. Natural trails change as recruited foragers take the route, which can create reinforcing feedback omitted here. Validation would randomly assign an obstruction to one of two otherwise matched food routes. Independent measurements would track trail strength, recent return loads, route traffic and time to renewed collection. Retention and inspection error would be estimated on separate trials. The held-out test would compare resource collection in the first six observation intervals and assess whether deposition feedback explains deviations from the prediction.

### Paired estimates

The comparator is trail following. The proposed rule is inspection blend. The score measures resource units foregone per tick, with lower scores preferred. The difference subtracts the comparator from the proposed rule. The last column counts identical scores.

| Setting | Worlds | Comparator | Proposed | Difference | Paired SE | Ties |
|:---|---:|---:|---:|---:|---:|---:|
| Development | 64 | 0.1089 | 0.03348 | -0.07545 | 0.002018 | 0 |
| Mechanism | 128 | 0.2232 | 0.02656 | -0.1967 | 0.002177 | 0 |
| Stress | 128 | 0.5946 | 0.007324 | -0.5873 | 0.001548 | 0 |

Under stress the mean favors the proposed rule. The proposed rule improves the score in 128 stress worlds and worsens it in 0. Stored decision records differ in 128 worlds. The recovery measure is defined as follows. Mean opportunity loss in the first six ticks following the obstruction. Its stress means are 1.25 for the comparator and 0.03092 for the proposal.

Controlled trail deposition omits feedback between each policy's recruitment and pheromone.

## Interpreting the contrasts

In [@fig:paired], a positive value favors the proposed policy after orienting each outcome to its preferred direction. Intervals describe Monte Carlo uncertainty under each specified generator. Reusing a seed across settings need not preserve every draw when program branches change. The intervals do not address model misspecification, repeated comparisons or uncertainty about real population parameters. A tie in a finite simulation leaves open differences on other histories.

![Squares show the original 128 pairs and circles the 512 new pairs. Whiskers extend 1.96 paired standard errors either side of each mean. Panels use different units.](figures/paired.png){#fig:paired width=100% fig-alt="Original and independently generated estimates under mechanism and stress. Positive differences favor the proposed rule."}

## How the advantage changes under stress

A score improvement counts as a win. We estimate the chance of a decisive pair and, conditional on a difference, the chance of a win. Both probabilities have independent symmetric beta priors with half-unit shapes. The table gives the posterior predictive probability of a win in a fresh simulation under each setting. When every pair ties, the conditional win probability stays at its prior.

For the magnitude comparison we orient each score difference $g$ so positive favors the proposal. We keep the same seed label $i$ across the two settings and calculate

$$
s_i=g_{i,\mathrm{stress}}-g_{i,\mathrm{mechanism}}.
$$ {#eq:md0883ca386be}

Shift is the mean of these changes in each study’s own score units. SD is the posterior standard deviation of the mean under uniform simplex weights on the observed seed labels. It describes sensitivity to their relative weights and cannot capture outcomes absent from the simulations.

| Study | Mechanism | Stress | Shift | SD |
|:---|---:|---:|---:|---:|
| Reserve | 0.8919 | 0.7915 | −0.2286 | 0.02021 |
| Trail | 0.9923 | 0.9923 | 0.3907 | 0.002042 |

The reserve cost contrast shrinks under joint stress. On the separate four-tick recovery endpoint with two workers removed, the mean development gain was 0.9375 for chance-level weak marks and 0.1328 for marks with accuracy 0.73. The trail comparison illustrates why the frequency of wins alone is incomplete. Inspection blending wins on every held-out seed in both settings, yet its advantage grows after obstruction. A field comparison would need route-specific yields and encounter identities measured before each allocation.

JAX computes the paired moments and predictive probabilities [@jaxteam]. RxInfer independently fits both probability factors [@bagaev2023]. Both use the same outcome records. Agreement checks the computations, while the simulation assumptions require separate validation.

# Independent validation

Calibration reduced cost in both settings. Its advantage narrowed as contact rate, reliability and removals changed together. The benefit of independent inspection grew when a persistent trail outlasted the route it described. In the following table, study I measures task and movement cost and study II measures resource loss per tick. A positive gain favors the proposed policy. Each row has 512 paired comparisons. SE denotes the Monte Carlo standard error.

| Study and setting | Gain | SE | Wins | Ties | Losses |
|:---|---:|---:|---:|---:|---:|
| I · mechanism | 0.2372 | 0.01093 | 429 | 5 | 78 |
| I · stress | 0.05851 | 0.007205 | 394 | 8 | 110 |
| II · mechanism | 0.1907 | 0.001235 | 512 | 0 | 0 |
| II · stress | 0.5811 | 0.001076 | 512 | 0 | 0 |

## Study I. Encounter quality and reserve activation

After experimental removal of active workers, previously inactive workers increased their activity and colonies maintained aggregate activity levels [@charbonneau2017reserve]. The synthetic queues separate two possible contributors to recovery, the amount of replacement labor available and the quality of information used to direct it. The removal study alone cannot identify the assumed reliability of a contact mark.

The independent simulation draws the initial priority from the stationary distribution of the symmetric chain. Separate random streams govern changes of priority, detection, channel identity and mark errors. A given opportunity can therefore be followed across all eight conditions without changing its underlying mark error. An independent evaluator accumulates arrivals minus service for each task and subtracts the lowest cumulative value reached so far, including zero. This recovers the waiting work even when surplus capacity cannot be carried forward. Movement charges enter only after the backlog has been reconstructed.

The development diagnostic holds weak-channel fidelity at either 0.50 or 0.73 and removes zero, two or three active workers per task. It averages the four-tick recovery gain across the two contact rates within a colony. With no removal, each task already has enough service to clear its largest arrival. Any backlog in that condition would indicate a scoring error.

An empirical comparison would estimate channel fidelity from encounters labeled independently of subsequent recruitment. Whole colonies would be held out, and sham and removal periods would share the same observation cadence. Unequal task durations could violate the assumed equivalence between a worker and one unit of service.

Stress changed the mean gain by -0.1787 (paired SE 0.01105). The complete policy outputs differed in 512 mechanism worlds and 512 stress worlds. The recovery endpoint was mean backlog over the first four ticks from the removal or sham checkpoint. Its proposed-minus-comparator contrast was -0.1105 under the mechanism and -0.04736 under stress.

Changing the symmetric beta shape from one half to one changed the predicted probability of a stress win from 0.7682 to 0.767.

## Study II. Trail allocation after route disruption

Moving a feeder elicited increased pheromone deposition from ants that experienced the change [@czaczkes2015deposition]. Our obstruction changes route yield while keeping deposition independent of the allocation policy. This isolates the contribution of fresh inspections, although recruitment that alters the subsequent trail could shorten or prolong the observed recovery.

A rectangular reduction in yield has a calculable effect on the trail. During the obstruction, the depression equals the yield drop multiplied by one minus the retention factor raised to the number of completed disrupted trips. After reopening, the accumulated depression decays geometrically. The independent generator evaluates this expression at each decision time. In particular, the first choice after obstruction still sees the original trail. A separate observation stream supplies each route’s private inspection error.

The independent evaluator multiplies the yield gap by the number of foragers sent to the poorer route. This makes a tie costless and exposes the fraction of choices that lose resources. On development draws we cross two retention values with three obstruction depths, including zero. The six-tick contrast measures the value of a faster response, conditional on trail dynamics held common across the two arms.

For a field test, estimate decay from time series following a pause in deposition and estimate inspection error from independently weighed loads. Reserve complete route pairs for evaluation. Measure the latency of the first change in traffic and cumulative load loss separately. Feedback between deposition and recruitment would require a new model of the trail.

Stress changed the mean gain by 0.3904 (paired SE 0.001159). The complete policy outputs differed in 512 mechanism worlds and 512 stress worlds. The recovery endpoint was mean opportunity loss in the first six ticks following the obstruction. Its proposed-minus-comparator contrast was -0.6622 under the mechanism and -1.189 under stress.

Changing the symmetric beta shape from one half to one changed the predicted probability of a stress win from 0.9981 to 0.9961.

# Prospective replication and sensitivity

We committed each protocol and the executable scoring rules to the public repository before drawing any labels for this replication. We used 512 fresh labels per study. Each label defines a matched comparison under the mechanism and stress settings. A diagnostic run restores one factor in the stress setting to its mechanism value. It shares that label and contributes no extra independent observation.

The primary estimate is the mean gain under stress. A positive gain favors the proposed policy in the study’s own units. Write $g_i(s)$ for the signed gain on label $i$ in setting $s$. If $r$ restores a single factor of the stress setting $s$, the paired sensitivity estimate and its Monte Carlo standard error are

$$
d_i = g_i(r)-g_i(s), \qquad
\bar d=\frac{1}{n}\sum_i d_i, \qquad
\mathrm{SE}(\bar d)=\sqrt{\frac{\sum_i(d_i-\bar d)^2}{n(n-1)}}.
$$ {#eq:pairedrestore}

The effect in [@eq:pairedrestore] measures how the policy comparison changes. A positive value can arise even when both policies deteriorate. Parentheses below give paired standard errors. A tie means equal utility on one label. The last column counts ties on which the full reference outputs differ, including differences in reported probabilities.

## Encounter quality and reserve activation

Does restoring the sparse encounter rate improve reserve allocation under worker loss? The diagnostic changes `sparse` from 0.15 to 0.28. We measure gain in task ticks plus deployment cost per tick.

| Setting | Gain (SE) | Wins | Ties | Losses | Changed ties |
|:---|---:|---:|---:|---:|---:|
| Mechanism | 0.2302 (0.01144) | 418 | 4 | 90 | 3 |
| Stress | 0.06072 (0.00752) | 381 | 5 | 126 | 5 |
| Restored | 0.07028 (0.006174) | 403 | 17 | 92 | 17 |

Stress minus mechanism was −0.1695 (0.01133). Restoration minus stress was 0.009565 (0.00625). The recovery endpoint was mean backlog over the first four ticks from the removal or sham checkpoint. Its stress difference, proposed minus baseline, was −0.052 (0.00718).

Restoring the sparse encounter rate changed the stress advantage only modestly. Event frequency and the fidelity of each mark remain separate explanations. A contact count alone cannot identify how much reserve allocation should change.

**Decision boundary.** At a single queue update, assigning reserve capacity to a queue removes the smaller of its positive unmet load and the reserve. A switch pays at that tick only if this relief exceeds the relief forgone at the other queue plus the switching charge.

## Trail allocation after route disruption

Does faster decay of obsolete evidence reduce the value of paid inspection? The diagnostic changes `retention` from 0.93 to 0.83. We measure gain in resource units foregone per tick.

| Setting | Gain (SE) | Wins | Ties | Losses | Changed ties |
|:---|---:|---:|---:|---:|---:|
| Mechanism | 0.1922 (0.001229) | 512 | 0 | 0 | 0 |
| Stress | 0.5837 (0.00095) | 512 | 0 | 0 | 0 |
| Restored | 0.3722 (0.0007154) | 512 | 0 | 0 | 0 |

Stress minus mechanism was 0.3916 (0.001254). Restoration minus stress was −0.2116 (0.0006262). The recovery endpoint was mean opportunity loss in the first six ticks following the obstruction. Its stress difference, proposed minus baseline, was −1.2 (0.004414).

Shortening trail persistence reduced the gain from fresh inspection. A faster loss of obsolete trail information gives the uninformed policy a way to recover even without paying for a new signal.

**Decision boundary.** Moving foragers from the poorer route to the richer one reduces one-interval regret by the number moved times the yield gap. Equal yields make different allocations score identically.

## Limits of the comparison

The two studies use different labels. The three settings within a study reuse labels, and the paired errors preserve this dependence. The restoration changes one parameter at the stressed values of all others. Its effect can differ at another point in the model. The Lean results establish conditional statements. The matching executable checks test their boundaries on constructed examples. Neither step establishes that the assumed data-generating process holds in the field.


# Exploratory sensitivity of the comparisons

We chose the following diagnostics after examining the registered outcomes. All calculations reuse the public labels. The comparisons describe what happens inside the simulators and supply no independent replication.

## Changing two assumptions together

Write $g_i(a,b)$ for the oriented gain on label $i$. The registered parameter moves from the stressed value $a_0$ to the restored value $a_1$. We repeat that comparison after changing a second parameter from $b_0$ to $b_1$. For each label we calculate

$$
I_i = [g_i(a_1,b_1)-g_i(a_0,b_1)]-[g_i(a_1,b_0)-g_i(a_0,b_0)].
$$ {#eq:twofactors}

The interaction in [@eq:twofactors] has the units of gain. We average it over 512 labels and calculate the standard error from the paired interactions. A small interaction can coexist with different gains throughout the grid. In a sequential simulation the same random stream can yield a different event sequence after the first parameter change.

## Task cost saved

Does contact density matter as much after losing fewer active workers?

The proposal `calibrated_marks` competes with `equal_marks`. Gain is measured in task ticks plus deployment cost per tick. The two gain columns vary `removal`.

| Sparse | Original 3, gain (SE) | Alternate 2, gain (SE) |
| --- | --- | --- |
| 0.15 | 0.060719 (0.0075203) | 0.31273 (0.018044) |
| 0.1825 | 0.062637 (0.0072095) | 0.32081 (0.017099) |
| 0.215 | 0.067322 (0.0064177) | 0.33151 (0.016198) |
| 0.2475 | 0.07151 (0.006263) | 0.35431 (0.016075) |
| 0.28 | 0.070284 (0.0061737) | 0.36098 (0.016758) |

The original endpoint change was 0.0095654 (0.0062502). The alternative change was 0.048252 (0.013702). Their paired interaction was **0.038686 (0.010148)** in the same units.

At the original setting of the second parameter, moving between endpoints changed the released observations for 512 labels, the pair of policy outputs for 512 and the pair of scores for 505. The gain changed for 492 labels. The winning policy switched strictly for 103. A policy output can include a probability even when the terminal action stays the same.

Restoring encounters helps more after two active workers are removed. With three removals the gain peaks at the penultimate rate, and 103 labels reverse the preferred policy between endpoints. The aggregate slope hides heterogeneity in task queues and available labor.

## Resource loss avoided

Does faster trail decay matter when private inspections are less reliable?

The proposal `inspection_blend` competes with `trail_following`. Gain is measured in resource units foregone per tick. The two gain columns vary `probe_noise`.

| Retention | Original 0.12, gain (SE) | Alternate 0.25, gain (SE) |
| --- | --- | --- |
| 0.93 | 0.58374 (0.00095002) | 0.46346 (0.0031093) |
| 0.905 | 0.50334 (0.00086166) | 0.38605 (0.0030962) |
| 0.88 | 0.4601 (0.00080717) | 0.34772 (0.0031101) |
| 0.855 | 0.37167 (0.00074625) | 0.2634 (0.0030937) |
| 0.83 | 0.37218 (0.00071542) | 0.26986 (0.0030264) |

The original endpoint change was -0.21157 (0.00062619). The alternative change was -0.19359 (0.0017538). Their paired interaction was **0.017972 (0.0018912)** in the same units.

At the original setting of the second parameter, moving between endpoints changed the released observations for 512 labels, the pair of policy outputs for 512 and the pair of scores for 512. The gain changed for 512 labels. The winning policy switched strictly for 0. A policy output can include a probability even when the terminal action stays the same.

Faster decay reduces the value of blending inspections into trail following under both noise levels. The largest step toward faster decay produces a small rebound at the end of both profiles. The interaction concerns the benefit of inspecting, without identifying the physical decay rate of any real trail.

The two cover panels show these gains in their respective units. Bars represent one paired standard error within a cell. A line joins evaluated settings to guide the eye. It does not specify an interpolation law.

## What is recovery worth?

Let $g$ denote mean gain and $r$ the proposed policy’s mean recovery loss minus the baseline’s. A nonnegative weight $t$ converts recovery units into score units. For this hypothetical tradeoff,

$$
U(t)=g-tr,\qquad
(\forall t\geq 0,\ U(t)>0)\ \Longleftrightarrow\ (g>0\ \land\ r\leq 0).
$$ {#eq:recoverysign}

The equivalence in [@eq:recoverysign] follows by testing zero and allowing arbitrarily large weights. Recovery may already contribute to the primary score. The weight measures an additional preference and needs a separate justification before practical use.

## How concentrated is a strict lead?

Orient individual contributions $x_i$ toward the leading arm. For any threshold $z\geq 0$, removing a set $D$ of at most $k$ labels discards a total bounded by

$$
\sum_{i\in D} x_i\ \leq\ kz+\sum_i\max(0,x_i-z).
$$ {#eq:omitpairs}

Each term is at most its capped part plus the positive excess. Sorting contributions from largest to smallest attains the worst removal. We report the smallest prefix that can erase the lead while retaining at least one label. A zero denotes an initial tie. If every pair favors one policy, no such prefix exists. The bound in [@eq:omitpairs] holds regardless of the probability that a particular pair goes missing.

| Setting | Study I omissions | Study II omissions |
|:---|---:|---:|
| Mechanism | 299 | None possible |
| Stress | 103 | None possible |
| Restored | 159 | None possible |

The deployment score advantage can disappear after 103 selected omissions under stress, compared with 299 in the mechanism setting. By contrast, each of the 512 paired resource trajectories favors the proposal in every setting of the second study. Even a single retained pair preserves the direction of that score comparison.

The accompanying Lean development proves the conditional inequalities and checks recorded comparisons. The proofs do not establish field validity or the appropriateness of any recovery weight.

## Distinguishing available workers from informative encounters

Colony activity can recover after active workers are removed as previously inactive workers begin working [@charbonneau2017reserve]. That aggregate recovery leaves open how the next task was chosen. A worker near a vacant task may encounter more relevant marks and take up the task sooner even if it gives every mark equal weight. Spatial opportunity can then mimic sensitivity to reliability.

Use independently annotated trajectories to compare two predictions on colonies withheld from model fitting. A proximity model predicts activation from location and time spent near vacant tasks. A second model also uses the history of contacts available before activation. Match workers on baseline activity and opportunity to encounter marks. Score the time to the first sustained task change as well as the colony backlog. If mark history adds no predictive value within matched opportunities, the reliability interpretation loses support.

Trail following poses a related ambiguity. Ants can adjust pheromone deposition when conditions change [@czaczkes2015deposition]. A trail that disappears quickly may reflect reduced replenishment as well as chemical decay. Compare route choices after naturally recorded obstructions with predictions based on separately estimated deposition and persistence. Hold out entire obstruction events. Measure early losses and later route occupancy independently. A model with adaptive deposition and no paid inspection that predicts both trajectories as well as the inspection model would weaken the case for attributing the simulated gain to private information.
