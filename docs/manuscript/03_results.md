# Results

We report the preregistered prospective contrasts first, because the stress contrast is the primary inferential target for each study, then the independent validation sample, the historical paired studies, the generative source-tracing study, the earlier controls, and post hoc exploratory sensitivity analyses. Estimates are paired by world; intervals shown in figures extend 1.96 paired standard errors either side of each mean. Units differ across studies and are kept separate. The primary contrasts across evidence stages are summarized in [@fig:evidence].

![Primary paired contrasts across evidence stages, oriented so positive values favor the proposed policy. Panel A: generative source-tracing study (lineage versus packets; simulation credits per colony, development 64 and held-out 128 worlds). Panel B: reserve activation (calibrated versus equal marks; task ticks plus deployment cost per tick). Panel C: trail allocation (inspection blend versus trail following; resource units foregone per tick). Within Panels B and C, rows show historical studies (128 worlds per setting), independent validation (512 labels per setting) and prospective replication (512 paired labels shared across settings); whiskers are 1.96 paired standard errors; values are read from the evidence files.](figures/evidence.png){#fig:evidence width=100% fig-alt="Three-panel forest plot of oriented paired gains across generative development 64 and held-out 128 worlds, historical 128-world studies, validation 512-label samples and prospective 512-label samples, with 1.96 paired SE whiskers and direct value labels; positive favors the proposal."}

## Primary prospective contrasts

The prospective registration fixed protocols and labels before new worlds were drawn, with 512 fresh paired labels per study shared across the mechanism, stress and restoration settings. Lower scores are better; positive gains favor the proposed policy. The primary and secondary gains, win, tie and loss counts, and changed ties are reported in [@tbl:prospective].

| Study and setting | Gain (SE) | Wins | Ties | Losses | Changed ties |
|:---|---:|---:|---:|---:|---:|
| I · mechanism | 0.2302 (0.01144) | 418 | 4 | 90 | 3 |
| I · stress | 0.06072 (0.00752) | 381 | 5 | 126 | 5 |
| I · restored | 0.07028 (0.006174) | 403 | 17 | 92 | 17 |
| II · mechanism | 0.1922 (0.001229) | 512 | 0 | 0 | 0 |
| II · stress | 0.5837 (0.00095) | 512 | 0 | 0 | 0 |
| II · restored | 0.3722 (0.0007154) | 512 | 0 | 0 | 0 |
: Prospective paired gains, paired standard errors, outcome counts and ties with changed reference outputs across 512 matched labels per study. {#tbl:prospective}

In Study I, weighting contact marks by channel reliability reduced task and deployment cost under stress by 0.06072 units per tick (paired SE 0.00752; 381 wins, 5 ties and 126 losses across 512 paired worlds). The mechanism-setting gain was 0.2302 (SE 0.01144), the stress-minus-mechanism shift was −0.1695 (SE 0.01133), restoring the sparse encounter rate from 0.15 to 0.28 gave a gain of 0.07028 (SE 0.006174), and restoration minus stress was 0.009565 (SE 0.00625). The stress recovery endpoint, mean backlog over the first four ticks from the checkpoint, had a proposed-minus-baseline contrast of −0.052 (SE 0.00718). Thus calibration remained favorable under stress on average, but the primary gain was much smaller than under the mechanism setting and 126 of 512 paired worlds moved against it.

In Study II, blending fresh private inspections into trail following reduced resource loss under stress by 0.5837 units per tick (SE 0.00095; 512 wins, no ties and no losses). The mechanism-setting gain was 0.1922 (SE 0.001229), the stress-minus-mechanism shift was 0.3916 (SE 0.001254), restoring retention from 0.93 to 0.83 gave a gain of 0.3722 (SE 0.0007154), and restoration minus stress was −0.2116 (SE 0.0006262). The six-tick recovery contrast under stress was −1.2 (SE 0.004414). Every paired stress world favored inspection blending, and every paired world retained ties or a favorable direction when posture was restored.

## Independent validation

The independent validation sample drew 512 fresh labels per study under the mechanism and stress settings and evaluated them with a second implementation and evaluator. The paired gains and outcome counts are reported in [@tbl:validation]. Calibration reduced cost in both settings, and its advantage narrowed as contact rate, reliability and removals changed together. The benefit of independent inspection grew when a persistent trail outlasted the route it described.

| Study and setting | Gain | SE | Wins | Ties | Losses |
|:---|---:|---:|---:|---:|---:|
| I · mechanism | 0.2372 | 0.01093 | 429 | 5 | 78 |
| I · stress | 0.05851 | 0.007205 | 394 | 8 | 110 |
| II · mechanism | 0.1907 | 0.001235 | 512 | 0 | 0 |
| II · stress | 0.5811 | 0.001076 | 512 | 0 | 0 |
: Independent validation paired gains across 512 labels per study and setting, with paired standard errors and outcome counts. {#tbl:validation}

For Study I, stress changed the mean gain by −0.1787 (paired SE 0.01105). Complete policy outputs differed in 512 mechanism worlds and 512 stress worlds. The recovery endpoint, mean backlog over the first four ticks from the removal or sham checkpoint, had a proposed-minus-comparator contrast of −0.1105 under the mechanism and −0.04736 under stress. Changing the symmetric beta shape from one half to one changed the predicted probability of a stress win from 0.7682 to 0.767. On the development diagnostic with two workers removed per task and no removal separately, the mean four-tick recovery gain was 0.9375 for chance-level weak marks and 0.1328 for marks with accuracy 0.73; the no-removal condition produced zero backlog, as expected.

For Study II, stress changed the mean gain by 0.3904 (paired SE 0.001159), complete policy outputs differed in 512 mechanism worlds and 512 stress worlds, and the six-tick recovery contrast was −0.6622 under the mechanism and −1.189 under stress. Changing the beta shape from one half to one changed the predicted stress win probability from 0.9981 to 0.9961. Both diagnostics and stress contrasts agree with the historical direction and magnitude. Historical 128-world and validation 512-label estimates are compared directly in [@fig:paired].

![Paired gains across historical (128 worlds) and independent validation (512 fresh labels) samples for Study I (task ticks plus deployment cost per tick) and Study II (resource units foregone per tick). Squares mark historical estimates and circles validation estimates; positive values favor the proposed policy after orienting each outcome so lower cost or loss is better. Whiskers extend 1.96 paired standard errors either side of each mean; panels use different units and row sample sizes.](figures/paired.png){#fig:paired width=100% fig-alt="Two-panel forest plot of paired gains across historical 128-world and validation 512-label samples for reserve activation and trail allocation; squares historical, circles validation, whiskers 1.96 paired SE, positive values favor the proposal."}

## Historical paired studies and derived stress summaries

The historical paired studies used 64 development worlds and 128 worlds in each of the mechanism and stress settings, reusing labels across settings. Comparator and proposed policy means, paired differences (proposed minus comparator, so negative values indicate lower cost or loss), paired standard errors and exact ties are reported in [@tbl:historical-reserve] and [@tbl:historical-trail].

| Setting | Worlds | Comparator | Proposed | Difference | Paired SE | Ties |
|:---|---:|---:|---:|---:|---:|---:|
| Development | 64 | 0.6957 | 0.5922 | -0.1035 | 0.02661 | 3 |
| Mechanism | 128 | 0.9976 | 0.7249 | -0.2727 | 0.02139 | 0 |
| Stress | 128 | 6.573 | 6.529 | -0.04409 | 0.0154 | 0 |
: Historical paired Study I estimates for equal marks (comparator) versus calibrated marks (proposed) in task ticks plus deployment cost per tick. {#tbl:historical-reserve}

| Setting | Worlds | Comparator | Proposed | Difference | Paired SE | Ties |
|:---|---:|---:|---:|---:|---:|---:|
| Development | 64 | 0.1089 | 0.03348 | -0.07545 | 0.002018 | 0 |
| Mechanism | 128 | 0.2232 | 0.02656 | -0.1967 | 0.002177 | 0 |
| Stress | 128 | 0.5946 | 0.007324 | -0.5873 | 0.001548 | 0 |
: Historical paired Study II estimates for trail following (comparator) versus inspection blend (proposed) in resource units foregone per tick. {#tbl:historical-trail}

In Study I the proposed rule improved the score in 102 stress worlds and worsened it in 26; stored decision records differed in 128 worlds. The stress recovery means were 2.642 for the comparator and 2.597 for the proposal. In Study II the proposed rule improved the score in 128 stress worlds and worsened it in 0, with stored decisions differing in 128 worlds; the stress recovery means were 1.25 for the comparator and 0.03092 for the proposal. These historical results motivated the larger validation and prospective samples.

A score improvement counts as a win. We estimated the chance of a decisive pair and, conditional on a difference, the chance of a win, using independent symmetric beta priors with half-unit shapes. The posterior predictive probability of a win in a fresh simulation under each setting is given in [@tbl:predictive], together with the mean stress-minus-mechanism shift from [@eq:stress-shift] and its posterior standard deviation under uniform simplex weights on the observed seed labels.

| Study | Mechanism | Stress | Shift | SD |
|:---|---:|---:|---:|---:|
| Reserve | 0.8919 | 0.7915 | −0.2286 | 0.02021 |
| Trail | 0.9923 | 0.9923 | 0.3907 | 0.002042 |
: Posterior predictive win probabilities, mean stress shift and sensitivity standard deviation under uniform simplex seed weights. {#tbl:predictive}

When every pair ties, the conditional win probability stays at its prior. The SD column describes sensitivity to relative seed weights and cannot capture outcomes absent from the simulations. The reserve cost contrast shrinks under joint stress, while the trail comparison illustrates why the frequency of wins alone is incomplete: inspection blending won on every held-out seed in both settings, yet its advantage grew after obstruction. JAX computes the paired moments and predictive probabilities and RxInfer independently fits both probability factors [@jaxteam; @bagaev2023]; both use the same outcome records. Agreement checks the computations, while the simulation assumptions require separate validation.

## Generative source-tracing study

On held-out colonies the lineage rule averaged 111.98 credits, compared with 113.42 under packet counting and 125.16 when frequency provided no independent state information. The paired differences are −1.44 credits (standard error 1.73) against packet counting and −13.18 credits (standard error 1.50) against frequency. Development lineage-minus-packet cost was −0.45 credits (standard error 1.10). Against packet counting, the held-out result is compatible with a small difference in queue-and-movement cost despite a stronger change in demand recovery.

The lineage rule reduced held-out Brier loss from 0.19583 to 0.14712, a paired reduction of 0.04871 (standard error 0.00269). In the same worlds it averaged 15.40 moves versus 15.83 for packet counting, while the policies completed 93.96 and 94.09 tasks. The average recorded work-rate recovery occurred at 3.74 ticks under lineage versus 3.70 under packet counting. The score improvement is therefore not an increase in throughput or an acceleration of this recovery endpoint. Shuffling task marks while preserving contacts raised the mean lineage score from 111.98 to 117.13, a paired difference of 5.15 credits (standard error 1.84) favoring intact labels. Under sham removal, lineage scores 78.20 credits. Removing active workers therefore increases mean cost under the lineage controller by 33.78 credits (standard error 3.94). The two arms share the complete checkpoint before the roster changes, and their mark-based Brier scores agree because the same marks drive the pressure likelihood.

::: {#ex:exact-copy-microcase .example title="Copied high marks and queue balance"}
In the exact-copy microcase, three identical high packets from one source at a fair prior and effective mark accuracy 4/5 give posterior 4/5 = 0.8 because the exact copies share one likelihood factor, exactly as one packet would ([@prop:ant-duplicate-posterior]). A queue starting with 3 waiting tasks that receives 4 and serves 5 retains 2 tasks, consistent with [@eq:ant-task-flow].
:::

The worked example in [@ex:exact-copy-microcase] records both the invariance statement and the queue-conservation check used by the executable and Lean proofs. Held-out colony scores across all five policies are reported in [@fig:panel7].

![Mean simulation credits per colony across 128 held-out worlds (lower is better). Lineage (proposal) averaged 111.98 credits versus 113.42 for packet counting (paired difference −1.442 credits, SE 1.727; 65 worlds favored lineage, 54 packets, 9 tied); frequency averaged 125.16, shuffled 117.13 and lineage sham 78.202.](figures/panel-7.png){#fig:panel7 width=94% fig-alt="Dot-and-interval chart of mean simulation credits per colony across 128 held-out worlds: lineage 111.98, packets 113.42, frequency 125.16, shuffled 117.13, lineage sham 78.202; paired lineage-minus-packets difference −1.442 credits (SE 1.727)."}

## Earlier controls and fixture panels

The earlier pilot panels report single-colony contrasts on the authored fixture rather than population estimates. After active-worker removal, the local-cue policies accumulated less unfinished work than the age-only policy: threshold and inferred each produced 21 backlog task-ticks versus 223 for age-only ([@fig:panel1]). Under active removal all three policies activated 8 of 8 surviving reserve workers, whereas under inactive-worker removal only age-only activated reserve workers (4 of 4 versus 0 of 4 for threshold and inferred; [@fig:panel2]). In the first ten follow-up ticks after active-worker removal, threshold and inferred each completed 125 tasks, matching the shared sham throughput level of 125, while age-only completed 106 ([@fig:panel3]). Under sham handling, where no workers were removed, age-only scheduled 8 switches while threshold and inferred scheduled 0 ([@fig:panel4]).

A robustness check across four seeds and three regimes of the authored fixture found that the cue-responsive policies differed in active-removal backlog in 7 of 12 feasible pairs: 2 of 4 pairs under the base fixture, 2 of 4 under rare cues and 3 of 4 under high demand ([@fig:panel5]). High demand also had 4 unavailable arm pairs. Across 16 matched removal histories, the sham-adjusted packet-minus-source backlog contrast widened as forced repetition increased: at repeat probabilities 0, 0.55 and 1 the mean contrasts were −2.375, −3.5 and −29.69 task-ticks, with paired standard errors 6.1, 6.1 and 22.61 and 1.96-SE intervals that all span zero on this authored fixture ([@fig:panel6]). These panels use backlog rather than the combined score and should not be pooled with the paired study estimates.

![Matched active-removal series with unequal total backlog across four seeds and three regimes of the authored fixture. Each bar splits a regime's 4 feasible pairs into pairs with different backlog (2, 2 and 3) and ties (2, 2 and 1); high demand also had 4 unavailable arm pairs. Overall, 7 of 12 feasible pairs differed.](figures/panel-5.png){#fig:panel5 width=94% fig-alt="Stacked horizontal bars of matched active-removal pairs with different backlog versus ties: Fixture 2 of 4, Rare cues 2 of 4, High demand 3 of 4; 7 of 12 feasible pairs differ."}

![Sham-adjusted packet-minus-source backlog contrast across 16 matched removal histories (unit: task-ticks; negative values indicate lower backlog under packet counting). Points show means at repeat probabilities 0, 0.55 and 1 (−2.375, −3.5 and −29.688 task-ticks); whiskers extend ±1.96 paired SE (6.103, 6.101 and 22.61; all intervals span zero).](figures/panel-6.png){#fig:panel6 width=94% fig-alt="Point-interval plot of sham-adjusted packet-minus-source backlog contrast in task-ticks across repeat probabilities 0, 0.55 and 1: means −2.375, −3.5 and −29.688 with 1.96-SE whiskers 6.103, 6.101 and 22.61 spanning zero."}

Two auxiliary formal controls sharpen the same information-boundary argument. In the local recruitment counterfactual, packet counting adds 0.019085 nats of expected log loss on duplicate sources and can switch on a repeated quiet label even when true need is low; the crossing is recorded in [@prop:copy-recruitment-threshold]. In the finite report-market scenarios, the calibrated maximum fee is 0.16502 nats for intact and permuted labels, randomized coarse reports carry a stale discount of 0.35196 nats with no priceable benefit, and early skipping yields a calibrated fee of 0.03943 nats. In the optional-sensing sweep no fee-grid point reduced expected terminal log loss relative to the best fixed schedule (peak saving 0.0 nats). These are exact finite calculations under stated models, not empirical estimates for ants.

## Exploratory two-assumption sensitivity

We chose the following diagnostics after examining the registered outcomes. All calculations reuse the public labels, including 512 prospective labels per study; the comparisons describe what happens inside the simulators and supply no independent replication. Write $g_i(a,b)$ for the oriented gain on label $i$. The registered parameter moves from the stressed value $a_0$ to the restored value $a_1$, and we repeat that comparison after changing a second parameter from $b_0$ to $b_1$. For each label we calculate

$$
I_i = [g_i(a_1,b_1)-g_i(a_0,b_1)]-[g_i(a_1,b_0)-g_i(a_0,b_0)].
$$ {#eq:twofactors}

The interaction in [@eq:twofactors] has the units of gain. We average it over 512 labels and calculate the standard error from the paired interactions. A small interaction can coexist with different gains throughout the grid, and in a sequential simulation the same random stream can yield a different event sequence after the first parameter change. The reserve grid in [@tbl:exploratory-reserve] varies sparse encounter rate under the original three removals and the alternate two removals, and the trail grid in [@tbl:exploratory-trail] varies retention under original probe noise 0.12 and alternate probe noise 0.25. Both grids are displayed in [@fig:sensitivity].

| Sparse | Original 3, gain (SE) | Alternate 2, gain (SE) |
| --- | --- | --- |
| 0.15 | 0.060719 (0.0075203) | 0.31273 (0.018044) |
| 0.1825 | 0.062637 (0.0072095) | 0.32081 (0.017099) |
| 0.215 | 0.067322 (0.0064177) | 0.33151 (0.016198) |
| 0.2475 | 0.07151 (0.006263) | 0.35431 (0.016075) |
| 0.28 | 0.070284 (0.0061737) | 0.36098 (0.016758) |
: Exploratory Study I gains in task ticks plus deployment cost per tick across sparse encounter rate and active removals (512 paired labels per cell). {#tbl:exploratory-reserve}

| Retention | Original 0.12, gain (SE) | Alternate 0.25, gain (SE) |
| --- | --- | --- |
| 0.93 | 0.58374 (0.00095002) | 0.46346 (0.0031093) |
| 0.905 | 0.50334 (0.00086166) | 0.38605 (0.0030962) |
| 0.88 | 0.4601 (0.00080717) | 0.34772 (0.0031101) |
| 0.855 | 0.37167 (0.00074625) | 0.2634 (0.0030937) |
| 0.83 | 0.37218 (0.00071542) | 0.26986 (0.0030264) |
: Exploratory Study II gains in resource units foregone per tick across retention and probe-noise levels (512 paired labels per cell). {#tbl:exploratory-trail}

![Exploratory two-assumption sensitivity grids reusing the 512 prospective labels per study. Left: Study I gain (task ticks plus deployment cost per tick) across sparse encounter rates under 3 versus 2 active removals; interaction 0.038686 (SE 0.01015). Right: Study II gain (resource units foregone per tick) across trail retention under probe noise 0.12 versus 0.25; interaction 0.017972 (SE 0.001891). Lines join evaluated settings; points show paired means and whiskers ±1.96 paired SE. These post hoc analyses are descriptive and reuse labels.](figures/sensitivity.png){#fig:sensitivity width=100% fig-alt="Two-panel line chart of exploratory sensitivity gains over sparse encounter rate (removal 3 versus 2) and trail retention (probe noise 0.12 versus 0.25), each with 512 paired labels, means with 1.96 paired SE whiskers and interaction estimates 0.038686 and 0.017972."}

For Study I, the original endpoint change was 0.0095654 (0.0062502), the alternative endpoint change was 0.048252 (0.013702), and their paired interaction in [@eq:twofactors] was 0.038686 (0.010148) in the same units. At the original setting of the second parameter, moving between endpoints changed the released observations for 512 labels, the pair of policy outputs for 512 and the pair of scores for 505; the gain changed for 492 labels and the winning policy switched strictly for 103. A policy output can include a probability even when the terminal action stays the same. Restoring encounters helps more after two active workers are removed; with three removals the gain peaks at the penultimate rate, and 103 labels reverse the preferred policy between endpoints. The aggregate slope hides heterogeneity in task queues and available labor.

For Study II, the original endpoint change was −0.21157 (0.00062619), the alternative endpoint change was −0.19359 (0.0017538), and their paired interaction in [@eq:twofactors] was 0.017972 (0.0018912). At the original setting of the second parameter, moving between endpoints changed the released observations for 512 labels, the pair of policy outputs for 512 and the pair of scores for 512; the gain changed for 512 labels and the winning policy switched strictly for 0. Faster decay reduces the value of blending inspections into trail following under both noise levels. The largest step toward faster decay produces a small rebound at the end of both profiles. The interaction concerns the benefit of inspecting, without identifying the physical decay rate of any real trail. Lines in [@fig:sensitivity] join evaluated settings to guide the eye and do not specify an interpolation law.

### What is recovery worth?

Let $g$ denote mean gain and $r$ the proposed policy's mean recovery loss minus the baseline's. A nonnegative weight $t$ converts recovery units into score units. For this hypothetical trade-off,

$$
U(t)=g-tr,\qquad
(\forall t\geq 0,\ U(t)>0)\ \Longleftrightarrow\ (g>0\ \land\ r\leq 0).
$$ {#eq:recoverysign}

The equivalence in [@eq:recoverysign] follows by testing zero and allowing arbitrarily large weights. Recovery may already contribute to the primary score, so the weight measures an additional preference and needs a separate justification before practical use.

### How concentrated is a strict lead?

Orient individual contributions $x_i$ toward the leading arm. For any threshold $z\geq 0$, removing a set $D$ of at most $k$ labels discards a total bounded by

$$
\sum_{i\in D} x_i\ \leq\ kz+\sum_i\max(0,x_i-z).
$$ {#eq:omitpairs}

::: {#prop:omission-bound .proposition title="Prefix omission bound for a strict lead"}
For oriented contributions $x_i$ and any threshold $z\geq 0$, every deletion of at most $k$ labels satisfies the bound in [@eq:omitpairs]. Each deleted contribution is at most $z$ plus its positive excess over $z$, and sorting contributions from largest to smallest attains the worst removal. If every pair favors one policy, no prefix can erase the lead while retaining at least one label.
:::

The bound in [@prop:omission-bound] holds regardless of the probability that a particular pair goes missing. We report the smallest prefix that can erase the lead while retaining at least one label; a zero denotes an initial tie, and None possible means every pair favors one policy. Results across settings are reported in [@tbl:omissions].

| Setting | Study I omissions | Study II omissions |
|:---|---:|---:|
| Mechanism | 299 | None possible |
| Stress | 103 | None possible |
| Restored | 159 | None possible |
: Smallest targeted omission prefix that can erase a strict score lead while retaining at least one paired label. {#tbl:omissions}

The deployment score advantage can disappear after 103 selected omissions under stress, compared with 299 in the mechanism setting. By contrast, each of the 512 paired resource trajectories favors the proposal in every setting of Study II, so even a single retained pair preserves the direction of that score comparison. The accompanying Lean development proves the conditional inequalities and checks recorded comparisons; the proofs do not establish field validity or the appropriateness of any recovery weight.

## What the evidence supports—and what it does not

**Primary evidence.** The prospective stress contrasts are the primary inferential target: calibration reduced task and deployment cost by 0.06072 units per tick (paired SE 0.00752; 381 wins, 5 ties, 126 losses), and inspection blending reduced resource loss by 0.5837 units per tick (SE 0.00095; 512 wins) across 512 paired worlds per study. These estimates are conditional on the specified synthetic generators and paired Monte Carlo uncertainty; they do not include model misspecification or real-colony sampling error.

**Secondary evidence.** Mechanism and restoration settings, stress shifts, recovery endpoints and predictive probabilities are secondary or descriptive. Calibration's advantage is larger under mechanism (0.2302) than under stress (0.06072), and restoring the sparse rate changes the stress gain only slightly (0.009565); faster trail decay lowers the inspection gain (restoration minus stress −0.2116). Historical and independent validation samples agree in direction and magnitude for both studies, and the pressure Brier loss improves under lineage (0.19583 to 0.14712) even where the colony-cost difference is uncertain.

**Null and negative findings.** In the generative held-out sample, lineage versus packet counting has a small mean cost difference of −1.44 credits (SE 1.73), with 54 adverse worlds against 65 favorable and 9 ties, and it does not increase throughput (93.96 versus 94.09 tasks) or accelerate the descriptive work-rate recovery endpoint (3.74 versus 3.70 ticks). The extension panel's three 1.96-SE intervals all span zero on the authored fixture, the optional-sensing sweep finds no fee-grid saving, and changing the symmetric beta prior shape barely moves the reserve stress win probability (0.7682 to 0.767). Frequency-only information is associated with a much worse colony score (125.16 credits) and no mark-likelihood update.

**Exploratory evidence.** The two-assumption grids and omission analyses were chosen after inspecting registered outcomes, reuse the public labels and make no multiplicity correction. They show that restoring encounters can help more with fewer removals (interaction 0.038686, SE 0.010148) and that faster decay reduces the value of inspection under both probe-noise levels (interaction 0.017972, SE 0.0018912), with 103 strict preference reversals between endpoints in Study I and 0 in Study II. They are descriptive sensitivity checks, not independent replications.

**Boundary of inference.** All experiments are simulated. Known channel calibration, available source lineage, fixed worker capacities and standardized trail deposition idealize ant colonies; the held-out generative filter retains the development transition law. Formal results such as [@prop:ant-duplicate-posterior], [@prop:trail-retention-excess] and [@prop:omission-bound] are conditional identities or bounds checked against constructed examples, not empirical findings. The archived worker-removal observations [@charbonneau2018data] remain reserved for a future validation study.
