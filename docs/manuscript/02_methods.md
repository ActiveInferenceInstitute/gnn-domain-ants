# Methods

The study combines earlier single-colony controls, a generative source-tracing study, and two linked paired-world studies with historical, validation and prospective samples. The design dimensions are summarized in [@tbl:design], and the protocol flow for both linked studies is shown in [@fig:design]. Throughout, the simulated colony is a formal model; observations and policies are synthetic, and no empirical colony trajectories were fitted.

## Design at a glance

| Design dimension | Study I · reserve activation | Study II · trail allocation |
|:---|:---|:---|
| Research question | Does calibrating contact marks improve reserve activation across encounter rates and worker removals? | Can fresh inspections reduce the cost of following persistent trails when a route deteriorates? |
| Unit of analysis and pairing | One paired world label; both policies receive the same exogenous demand, contacts, queue noise and checkpoint. | One paired world label; both policies receive the same route yields, obstruction, trail and inspection noise. |
| Proposal and baseline | `calibrated_marks` weights marks by channel log-likelihood; `equal_marks` gives one vote per mark. | `inspection_blend` combines trail and private probe; `trail_following` chooses the strongest trail. |
| Information boundary | Marks, channel calibrations, local service capacity and roster; no direct arrival state or future work ([@def:information-boundary]). | Current trail, noisy private probes and cohort; no true route yield or obstruction end ([@def:information-boundary]). |
| Primary outcome and units | Task ticks plus deployment cost per tick; lower is better; deployment cost 0.18 per switch ([@eq:ant-reserve-score]). | Resource units foregone per tick; lower is better ([@eq:trail-regret]). |
| Recovery endpoint | Mean backlog over the first four ticks from the removal or sham checkpoint. | Mean opportunity loss in the first six ticks following the obstruction. |
| Settings | Development: sparse 0.40, weak accuracy 0.57. Mechanism: sparse 0.28, weak accuracy 0.51, removal 2. Stress: sparse 0.15, weak accuracy 0.50, removal 3. Restored: sparse 0.28 with other factors at stress. | Development: retention 0.68, obstruction 0.37. Mechanism: retention 0.83, obstruction 0.45. Stress: retention 0.93, obstruction 0.54, duration 12. Restored: retention 0.83 with other factors at stress. |
| Sample sizes | Historical: 64 development, 128 mechanism and 128 stress worlds. Validation: 512 fresh labels per setting. Prospective: 512 fresh labels shared across settings. | Historical: 64 development, 128 mechanism and 128 stress worlds. Validation: 512 fresh labels per setting. Prospective: 512 fresh labels shared across settings. |
| Uncertainty | Paired standard deviation divided by sqrt(n) on within-label differences; 1.96-SE intervals in figures; labels reused across settings are dependent. | Same paired Monte Carlo uncertainty; units and scales are study-specific. |
: Design at a glance for the two linked paired-world studies, with values read from the study design, protocol and evidence records. {#tbl:design}

![Design at a glance for the two linked paired-world studies. Both studies compare a proposed policy with a baseline on the same exogenous world, observation stream and checkpoint, with hidden states never observed. Study I manipulates encounter rate, weak-channel accuracy and active-worker removal; Study II manipulates trail retention, obstruction depth and duration. Historical studies use 64 development and 128 evaluation worlds per setting; independent validation and prospective replication use 512 paired labels per study. Prospective labels are shared across mechanism, stress and restoration settings; restoration changes one factor of the stress setting back to its mechanism value.](figures/design.png){#fig:design width=100% fig-alt="Protocol schematic of two linked paired-world studies showing hidden state, observed signals, proposed versus baseline policy, primary outcome units, settings, and sample sizes of 64 development, 128 historical evaluation, 512 validation and 512 prospective labels."}

## Original fixture, controls and reserve definition

The earlier pilot fixture places 24 simulated workers in three zones, eight per zone, with two service queues and one reserve pool. At each tick each task zone receives five base arrivals plus up to two Bernoulli draws (probability 0.55 each), the policy observes local cues and contact marks, and tasks are served up to available capacity. The fixture uses 40 baseline ticks, 80 follow-up ticks, removal of four eligible workers, a cue cap of three, missing-cue probability 0.15, duplicate probability 0.55 and a threshold cue of three. Each worker supplies one unit of service per completed task and has a fixed preferred task used by the age-only control; the original controls are a single authored colony and are used for diagnostic illustration rather than population inference.

::: {#def:reserve-activation .definition title="Reserve worker and assignment"}
A reserve worker is on the active roster but assigned to neither task zone. Activation places a reserve worker in a task zone after a movement delay (one relocation tick in the generative model and two switch ticks in the pilot fixture). Service requires that work is available and that the worker is ready.
:::

By [@def:reserve-activation], staffing and completed tasks are distinct. In the original fixture, 24 workers occupy three zones of eight; after 40 baseline ticks, each policy forks the same baseline into active-removal, inactive-removal and sham arms, and four eligible workers are removed in each removal arm before follow-up observations. The sham replay retains the original roster. Workers move from the nest to a task zone and persist there for the rest of the run; in the pilot fixture a switch commits the worker for two ticks before it can serve in the destination zone. Each task serves available work up to the number of workers available to it that tick.

$$
F_{it}=\min(Q_{it}+A_{it},C_{it}),\qquad
Q_{i,t+1}=Q_{it}+A_{it}-F_{it}.
$$ {#eq:ant-task-flow}

The retained queues, service counts and arrival totals are checked against [@eq:ant-task-flow] from the shared checkpoint through the end of the run, and the queue-conservation identity is certified in `formal/Domain.lean`.

## Generative source-tracing study

The generative study asks whether tracing the source of task marks improves reallocation after active workers are removed. Two task zones independently transition between low and high task pressure. Given pressure, the number of arrivals in a tick is binomial over five opportunities with probabilities 0.18 and 0.69. In the development generator the transition probabilities are 0.16 from low to high and 0.77 to remain high; the held-out generator uses longer expected high bursts (0.13 and 0.88), more duplication (0.82 versus 0.48), lower mark accuracy (0.74 versus 0.80) and changed capacities for two workers. The policy filter retains the development law, so the held-out setting also tests a form of model misspecification. Exogenous capacity and readiness, task arrivals, queue noise and encounter marks are shared across policies.

::: {#def:information-boundary .definition title="Admissible policy observation"}
At decision tick $t$, a policy may access only the public roster and assignments, the local queue cue, the current contact messages including any supplied source labels, and its own previous actions and beliefs. It may not access the generative latent state (task pressure or route yield), future arrivals, the counterfactual policy's internal state, or the remaining duration of an obstruction. The evaluator may use latent states only after decisions are fixed.
:::

The boundary in [@def:information-boundary] recurs in both linked studies and in the earlier controls. Eight workers have heterogeneous capacities by task and initially occupy two tasks and the reserve pool. The first seven ticks use common fixed starting positions. At tick seven two active workers are removed before observations and movement, and the same removal applies across policy arms; the sham replay retains the original roster. Workers can travel between tasks or return to reserve, and a moving worker supplies no service that tick. Each task serves available work up to the total capacity of its ready workers. The full follow-up score sums closing queues over the post-checkpoint ticks and adds movement and active-worker charges:

$$
S=\sum_{t=t_0}^{T-1}\left(Q_{1t}+Q_{2t}\right)+0.65\,M+0.22\sum_{t=t_0}^{T-1}A_t,\qquad t_0=7,\quad T=28,
$$ {#eq:ant-score}

where $Q_{it}$ is the closing queue of task $i$ at tick $t$, $M$ is the number of worker relocations, and $A_t$ is the number of active workers at tick $t$. Lower $S$ is better, and units are simulation credits per colony. [@eq:ant-score] also shows why pressure estimation and colony cost need not move together: a relocation can reduce future backlog while paying the 0.65 move charge and losing immediate service.

One or two sources contact each zone per tick, independently of hidden task pressure. A source with mark accuracy $\alpha$ carries a single noisy high or low reading and emits one or three exact packets. The policy receives these messages and a noisy clipped queue cue. It models the mark likelihood separately and uses the queue cue in the movement rule to avoid treating a policy-affected queue as an independent observation of latent pressure:

$$
b_t(s)\propto b_t^-(s)\prod_{\ell\in\mathcal L_t}
P(M_{\ell t}=m_{\ell t}\mid s).
$$ {#eq:ant-lineage-posterior}

The lineage arm uses one factor per distinct source in [@eq:ant-lineage-posterior]. Packet counting uses one factor per packet. The frequency arm keeps the contact count and no mark likelihood because the count is independent of pressure by design. The shuffled arm permutes labels within each task and multiplicity stratum after the checkpoint, preserving every per-tick contact count, packet ancestry and the marginal packet histogram; it uses the same lineage inference with these reassigned labels. The lineage-sham arm skips removal while keeping the lineage controller.

::: {#prop:ant-duplicate-posterior .proposition title="Exact copies preserve the posterior"}
If the likelihood of an exact-copy tuple equals the likelihood of its first mark in every state, then a positive-probability tuple and the original mark yield the same posterior.
:::

The domain Lean file proves [@prop:ant-duplicate-posterior] by equality of likelihood and predictive normalizers and proves conservation of queue mass in [@eq:ant-task-flow]. The allocation rule evaluates one worker relocation at a time against staying put. It forecasts available work from the noisy cue and filtered arrivals and trades predicted shortage against active staffing and moving. Surviving workers may retain their roles or move, and no removed worker can re-enter. Besides the combined score in [@eq:ant-score], recovery is measured by pressure Brier loss; a secondary descriptive measure records the first three-tick window attaining 80% of the pre-removal work rate, with incomplete recovery censored at the horizon.

## Study I: encounter reliability and reserve activation

At each tick in Study I, one of two tasks receives three units of work and the other receives one. A symmetric two-state chain governs the identity of the busier task, with persistence 0.81. Each of 12 contact opportunities is detected at a sparse or dense rate (0.28 or 0.82), and each detected opportunity emits a binary mark through a strong channel (accuracy 0.85) or a weak channel (accuracy 0.73 when clean; 0.57, 0.51 or 0.50 in the development, mechanism and stress settings). Each opportunity yields at most one independent mark, so this study isolates reliability without duplicated evidence. The colony observes the emitted marks, their channel calibrations and local service capacity. It has no direct observation of the arrival state or future work ([@def:information-boundary]). With mark $m_j$ and correct-label probability $a_j$, the calibrated assignment sends the reserve to the task favored by the sign of [@eq:calibrated-log-odds]:

$$
\sum_j (2m_j-1)\log\frac{a_j}{1-a_j}.
$$ {#eq:calibrated-log-odds}

The comparator gives each mark one vote. Both retain the previous assignment at a tie. Unfinished work carries forward after service and switching carries a fixed charge of 0.18 per switch. Each simulated demand history supplies a fully crossed sparse or dense contact process, a cleaner or noisier weak channel, and an active-removal or sham checkpoint; the eight cells use matched opportunity draws. The primary score in [@eq:ant-reserve-score] averages backlog plus deployment cost across cells and ticks:

$$
S_I=\frac{1}{|\mathcal{C}|\,T}\sum_{c\in\mathcal{C}}\sum_{t=0}^{T-1}\left[Q_{1t}^{(c)}+Q_{2t}^{(c)}+0.18\,\mathbf{1}\{a_t^{(c)}\neq a_{t-1}^{(c)}\}\right],
$$ {#eq:ant-reserve-score}

with eight crossed conditions ($|\mathcal{C}|=8$), 24 ticks ($T=24$), and the initial assignment acting as the previous assignment at tick zero. Early recovery averages backlog over four ticks starting at the checkpoint. Under mechanism settings removal is 2 workers per task; under stress removal is 3, the sparse rate is 0.15 and the weak channel is at 0.50. We predict the largest calibration benefit when meaningful strong marks coexist with abundant weak marks near chance and service deficits make incorrect deployment costly; very sparse encounters can leave both rules without enough evidence.

**Decision boundary.** At a single queue update, assigning reserve capacity to a queue removes the smaller of its positive unmet load and the reserve. A switch pays at that tick only if this relief exceeds the relief forgone at the other queue plus the switching charge of 0.18.

## Study II: trail allocation after route obstruction

A persistent trail can direct workers toward a consistently rewarding route. After an obstruction, the same trail can encourage continued allocation to a route whose yield has declined. Study II asks whether giving current route inspections weight alongside trail intensity reduces lost collection during a temporary obstruction. One route starts with higher expected yield (0.88 versus 0.59), with its identity randomized by seed. At tick 10 its expected yield drops temporarily by 0.45 (0.37 in development and 0.54 under stress; duration 8 ticks, or 12 under stress), allowing the alternative to become more productive. Standardized sentinel trips deposit a signal after each tick. For route $i$, the trail observed at the following tick follows [@eq:trail-update]:

$$
\tau_{i,t+1} = \rho\tau_{i,t}+(1-\rho)y_{i,t},
$$ {#eq:trail-update}

where $y_{i,t}$ is the route's expected resource yield and $\rho$ is the persistence of the previous trail (0.68 in development, 0.83 under mechanism, 0.93 under stress). Policies can see the current trail and noisy private inspection signals (probe noise 0.12) but have no access to true yield or the remaining duration of the disruption ([@def:information-boundary]). The trail-following policy chooses the strongest trail. The inspection-blend policy also weights the current noisy inspections using probe weight 0.72. Both send the same cohort of five foragers and face the same obstruction and inspection errors.

::: {#prop:trail-retention-excess .proposition title="Trail excess scales with retention"}
Let $\tau_{i,t}$ be the trail observed before a tick and $y_{i,t}$ the current expected yield of route $i$ under retention $\rho$. After one standardized update in [@eq:trail-update], the excess of trail over current yield satisfies $\tau_{i,t+1}-y_{i,t}=\rho(\tau_{i,t}-y_{i,t})$. An obsolete positive excess shrinks by a factor $\rho$ per update and persists longer when $\rho$ is closer to one.
:::

The identity in [@prop:trail-retention-excess] is certified as `retained_trail_excess` in `formal/Paired.lean`. It explains the design prediction: strong trail persistence should lengthen the interval during which a trail points toward the poorer route, and an inspection signal should help most during that interval when the yield difference exceeds the error of an inspection. High inspection error could also cause unnecessary switching before or after the obstruction. The score in [@eq:trail-regret] is expected yield foregone relative to allocating the cohort to the more productive route each tick:

$$
r_t=F\max_i y_{it}-\sum_i n_{it}y_{it},
$$ {#eq:trail-regret}

where $F=5$ foragers, $n_{it}$ is the number allocated to route $i$ at tick $t$, and the score averages $r_t$ over 28 ticks; recovery restricts the average to the first six ticks of the obstruction. Thus a tie costs nothing and the fraction of choices that lose resources is exposed separately. Standardized deposition holds trail history fixed across the two policies; natural trails change as recruited foragers take the route, which can create reinforcing feedback omitted here. On development draws we cross two retention values with three obstruction depths, including zero; the six-tick contrast measures the value of a faster response conditional on trail dynamics held common across arms.

**Decision boundary.** Moving foragers from the poorer route to the richer one reduces one-interval regret in [@eq:trail-regret] by the number moved times the yield gap. Equal yields make different allocations score identically.

## Paired estimands, uncertainty and independent replication

The validation protocol separates the aims, data-generating mechanisms, estimands, methods and performance measures [@morris2019simulation]. A second implementation draws each world, and both policies receive the same admissible observations. A second evaluator reconstructs charges and recovery from the realized decisions. The experiment shares model assumptions and policy definitions with the historical study, and the prospective protocol was committed before drawing new labels in the spirit of preregistration [@nosek2018preregistration].

Let $g_{ic}$ be the oriented score gain for paired world $i$ in condition $c$, with positive values favoring the proposed policy. Each label is reused across the mechanism, stress and restoration conditions. The unit of uncertainty is the paired world. For $n$ paired worlds we estimate the change in effect and its Monte Carlo variance by

$$
d_i = g_{i,S}-g_{i,M}, \qquad
\widehat{\Delta}=\frac{1}{n}\sum_{i=1}^{n}d_i, \qquad
\widehat{\mathrm{Var}}(\widehat{\Delta}) =
\frac{\sum_{i=1}^{n}(d_i-\widehat{\Delta})^2}{n(n-1)}.
$$ {#eq:paired-estimand}

::: {#def:primary-contrast .definition title="Oriented paired gain and Monte Carlo standard error"}
For a study, condition contrast and paired world label $i$, let $g_{ic}$ denote the oriented score gain with positive values favoring the proposal, let $d_i$ be the within-label difference in [@eq:paired-estimand], and let $\widehat{\Delta}$ be its sample mean over $n$ paired labels. The paired Monte Carlo variance estimate is the second line of [@eq:paired-estimand], with standard error $\widehat{\mathrm{SE}}(\widehat{\Delta})=\sqrt{\widehat{\mathrm{Var}}(\widehat{\Delta})}$. Reported intervals span $\widehat{\Delta}\pm 1.96\,\widehat{\mathrm{SE}}(\widehat{\Delta})$. They describe variability over generated worlds under the specified generator and exclude model misspecification, multiplicity and uncertainty about a real population.
:::

The convention in [@def:primary-contrast] fixes the sign convention, denominator and uncertainty statement used for every paired estimate in the Results. For magnitude comparisons across settings we orient each difference so that positive favors the proposal, keep the same world label $i$ across settings, and calculate

$$
s_i=g_{i,\mathrm{stress}}-g_{i,\mathrm{mechanism}}.
$$ {#eq:stress-shift}

A diagnostic restoration changes one factor of the stress setting back to its mechanism value while keeping the same label; its paired contrast and Monte Carlo standard error are

$$
d_i = g_i(r)-g_i(s), \qquad
\bar d=\frac{1}{n}\sum_i d_i, \qquad
\mathrm{SE}(\bar d)=\sqrt{\frac{\sum_i(d_i-\bar d)^2}{n(n-1)}}.
$$ {#eq:pairedrestore}

The effect in [@eq:pairedrestore] measures how the policy comparison changes. A positive value can arise even when both policies deteriorate. The restoration changes one parameter at the stressed values of all others, so its effect need not generalize to another point in the model. A zero denotes equal utility on one label, while a recorded decision difference can occur with equal utility because policy outputs include probabilities and intermediate records. The paired inference record is replayed with Python, JAX and RxInfer [@jaxteam; @bagaev2023]; agreement among engines checks the computation while the simulation assumptions require separate assessment.

## Earlier local recruitment control and auxiliary formal checks

The earlier local recruitment control tests whether duplicated effort reports can change a one-decision threshold. It preserves explicit controls for removal and source duplication, and it operates on a counterfactual channel with authored class-conditional labels rather than on colony trajectories.

::: {#prop:copy-recruitment-threshold .proposition title="A copied quiet label can trigger recruitment without adding information"}
An exact copy of a binary effort label leaves its likelihood ratio unchanged. With queue cue two, one quiet label or a known copy of it gives a high-need probability of $3/5$. Treating the copy as independent yields $9/13$. The authored switching threshold of $0.65$ lies between these scores.
:::

The crossing in [@prop:copy-recruitment-threshold] is certified by `formal/Domain.lean` and reproduced in the domain experiment. Separate finite controls examine the decision-theoretic price of degraded reports [@blackwell1953] and optional sensing: `formal/ReportMarket.lean` and `formal/PaidRead.lean` treat supported decoders under a finite prior, and the acquisition sweep checks whether conditioning a second reading on the first improves expected terminal log loss. These controls share the same information-boundary logic as the main studies but remain synthetic, finite and conditional.
