# Methods

## Demand, workflow and removal

Two zones independently transition between low and high task pressure. Given pressure, the number of arrivals in a tick is binomial over five opportunities with probabilities 0.18 and 0.69. The development transition probabilities are 0.16 for low to high and 0.77 for high to high. The held-out generator uses longer expected high bursts, more duplication, lower mark accuracy, and changed capacities for two workers. The policy filter retains the development law. Exogenous capacity and readiness, task arrivals, queue noise and encounter marks are shared across policies.

::: {#def:reserve-activation .definition title="Reserve worker and assignment"}
A reserve worker is on the active roster but assigned to neither task zone. Activation places a reserve worker in a task zone after one movement tick. Service requires that work is available and the worker is ready.
:::

By [@def:reserve-activation], staffing and completed tasks are distinct. Eight workers have heterogeneous capacities by task and initially occupy two tasks and the reserve pool. The first seven ticks use common fixed starting positions. At tick seven two active workers are removed before observations and movement, and the same removal applies across policy arms. The sham replay retains the original roster. Workers can travel between tasks or return to reserve, and a moving worker supplies no service that tick. Each task serves available work up to the total capacity of its ready workers.

$$
F_{it}=\min(Q_{it}+A_{it},C_{it}),\qquad
Q_{i,t+1}=Q_{it}+A_{it}-F_{it}.
$$ {#eq:ant-task-flow}

The retained queues, service counts and arrival totals are checked against [@eq:ant-task-flow] from the shared checkpoint through the end of the run.

## Mark lineage and allocation policy

One or two sources contact each zone per tick, independently of hidden task pressure. A source with mark accuracy $\alpha$ carries a single noisy high or low reading and emits one or three exact packets. The policy receives these messages and a noisy clipped queue cue. It models the mark likelihood separately and uses the queue cue in the movement rule to avoid treating a policy-affected queue as an independent observation of latent pressure.

$$
b_t(s)\propto b_t^-(s)\prod_{\ell\in\mathcal L_t}
P(M_{\ell t}=m_{\ell t}\mid s).
$$ {#eq:ant-lineage-posterior}

The lineage arm uses one factor per distinct source in [@eq:ant-lineage-posterior]. Packet counting uses one factor per packet. The frequency arm keeps the count and no mark likelihood because the count is independent of pressure by design. The shuffled arm permutes labels within each task and multiplicity stratum after the checkpoint, preserving every per-tick contact count, packet ancestry and the marginal packet histogram. It uses the same lineage inference with these reassigned labels.

The allocation rule evaluates one worker relocation at a time against staying put. It forecasts available work from the noisy cue and filtered arrivals and trades predicted shortage against active staffing and moving. Surviving workers may retain their roles or move, and no removed worker can reenter. The score is task backlog summed across ticks plus 0.65 per move and 0.22 per active worker-tick. Recovery measures pressure Brier loss, and a secondary descriptive measure records the first three-tick window attaining 80% of pre-removal work rate. Incomplete recovery remains censored at the horizon.

::: {#prop:ant-duplicate-posterior .proposition title="Exact copies preserve the posterior"}
If the likelihood of an exact-copy tuple equals the likelihood of its first mark in every state, then a positive-probability tuple and the original mark yield the same posterior.
:::

The domain Lean file proves [@prop:ant-duplicate-posterior] by equality of likelihood and predictive normalizers and proves conservation of queue mass in [@eq:ant-task-flow]. The paired experiment uses 64 development and 128 held-out colony worlds. Standard errors are computed from colony-level paired score differences.

## Earlier local recruitment control


::: {#prop:copy-recruitment-threshold .proposition title="A copied quiet label can trigger recruitment without adding information"}
An exact copy of a binary effort label leaves its likelihood ratio unchanged. With queue cue two, one quiet label or a known copy of it gives a high-need probability of $3/5$. Treating the copy as independent yields $9/13$. The authored switching threshold of $0.65$ lies between these scores.
:::

## Independent simulation protocol

The validation protocol separates the aims, data-generating mechanisms, estimands, methods and performance measures [@morris2019simulation]. A second implementation draws each world. Both policies receive the same admissible observations. A second evaluator reconstructs charges and recovery from the realized decisions. The experiment shares model assumptions and policy definitions with the earlier study.

Let $g_{ic}$ be the score gain for world $i$ in condition $c$, oriented so a benefit is positive. Each label is reused across the mechanism and stress conditions. The unit of uncertainty is the paired world. For $n=512$ we estimate the change in effect and its Monte Carlo variance by

$$
d_i = g_{i,S}-g_{i,M}, \qquad
\widehat{\Delta}=\frac{1}{n}\sum_{i=1}^{n}d_i, \qquad
\widehat{\mathrm{Var}}(\widehat{\Delta}) =
\frac{\sum_{i=1}^{n}(d_i-\widehat{\Delta})^2}{n(n-1)}.
$$ {#eq:m5e24285ad9e2}

This estimator retains within-label dependence. Differences between settings can combine several changes to the world law. Sensitivity checks using development labels isolate particular changes. Uncertainty about a real population or a misspecified simulator is outside this calculation.
