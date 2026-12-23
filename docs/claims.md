# Evidence and claim provenance

| Claim | Source or executable measurement | Scope |
|---|---|---|
| Harvester ant encounters with midden workers were associated with task entry. | Gordon and Mehdiabadi (1999), p. 370 abstract, [author copy](https://web.stanford.edu/~dmgordon/previous/GordonMehdiabadi1999.pdf). The second abstract result relates encounter rate per minute to subsequent midden work. | Observational association in a different species and task setting. It does not identify the simulator’s update rule. |
| Workers entered a reserve cohort after removal of active workers in the motivating study. | Charbonneau et al. (2017), Abstract and Results by treatment, [article](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0184074). | Extension measures first completed modeled task, whereas the field study used observed behavioral activity. |
| Backlog contrast widened at forced repetition while mean final activation was unchanged relative to sham. | scripts/extension.py::simulate and build → evidence/extension.json, packet_minus_unique_active_minus_sham and worlds. tests/score_domain.py::walk independently reconstructs service. | Sixteen matched histories in the same authored initial colony. |
| Packet counts, physical outcomes and activation times are invariant to source-only repeat probability in the controls. | src/gnn_ant_labor/encounters.py, lineage.py and domain.py establish the mechanism. scripts/extension.py checks the invariants for each arm. | Requires the absence of heterogeneous task reports in the nest. |
| Earlier pilot and cue/dropout readings. | evidence/pilot.json, evidence/robustness.json, evidence/model-study.json and evidence/acquisition.json. | Synthetic fixture studies. |

No archived worker-level observations were fitted. Generalization to other initial colonies, queues with turnover, differentiated effort labels and altered task access remains unverified.

## Copied effort labels and recruitment

- A counterfactual one-decision channel permits both evidence labels. Counting a known copy as independent at cue two adds 0.019085 nats of expected log loss and gives a 40% switch probability under low need. The [study output](../evidence/domain-check.json) retains exact conditional switch risks and the [reproduction script](../scripts/domain_check.py) runs the actual local policy interface.
- [Domain.lean](../formal/Domain.lean) proves label recovery and verifies the threshold crossing. The [tests](../tests/test_domain_check.py) verify that on distinct sources the two counting rules agree. Colony feedback and real encounter-label frequencies are outside the local check.

## Binding the formal and numerical controls

Read [the exact domain statements](../formal/Domain.lean) alongside [the domain experiment](../evidence/domain-check.json), its [implementation](../scripts/domain_check.py) and [tests](../tests/test_domain_check.py). The proof obligation and the reproducible numerical comparison have different scopes.

The [price and classification comparison](../evidence/report-market.json) comes from [the finite experiment](../scripts/report_market.py), with [negative controls](../tests/test_report_market.py). [ReportMarket.lean](../formal/ReportMarket.lean) treats supported decoders under a finite prior. [PaidRead.lean](../formal/PaidRead.lean) handles the single reading and the inclusion of fixed plans. [Blackwell (1953)](https://doi.org/10.1214/aoms/1177729032) supplies the comparison-of-experiments context. The publication metadata and DOI were cross-checked against the local benchmark bibliography and the FEP Formal bibliography. The particular swap kernel, price rule and measurements are local derivations.

## Generative study

Does tracing the source of task marks improve reallocation after removing active workers?

The [study protocol](generative.md) specifies the estimand and an independent small example. The [matched results](../evidence/generative.json) bind the settings, implementation, two ledgers and split-level summaries. The contrast is lineage minus packets. Synthetic task demands and sensor lineage have not been calibrated to individual ants.

## Prospective replication, validation and sensitivity

| Claim | Source or executable measurement | Scope |
|---|---|---|
| Under stress, calibrated marks reduced task and deployment cost by 0.06072 units per tick (paired SE 0.00752; 381 wins, 5 ties, 126 losses in 512 paired worlds). | `evidence/public-summary.json` and `evidence/public-primary.json`; protocol `studies/primary/protocol.json`; registration commit `c61eca1a7e117a92ab82aafc009e1199a947c4c8`. | Synthetic prospective paired worlds; labels shared across mechanism, stress and restoration settings; no empirical colony validation. |
| Under stress, inspection blending reduced resource loss by 0.5837 units per tick (paired SE 0.00095; 512 wins in 512 paired worlds). | `evidence/public-summary.json` and `evidence/public-second.json`; protocol `studies/second/protocol.json`. | Synthetic prospective paired worlds; units differ from Study I; no empirical route validation. |
| Independent validation reproduced the direction and approximate magnitude under mechanism and stress with 512 labels per setting. | `evidence/validation-summary.json`; `evidence/diagnostics-primary.json`; `evidence/diagnostics-second.json`. | Independent generator and evaluator sharing model assumptions; Monte Carlo intervals only. |
| Two-assumption grids and omission analyses are post hoc and reuse the 512 public labels per study. | `exploratory/primary.json`, `exploratory/second.json`, `exploratory/margins.json`; Lean-checked margins in the formal checks. | Descriptive sensitivity within the simulators; no multiplicity correction or independent replication. |
| Trail retention scales obsolete trail excess by `rho` after one standardized update and the omission bound limits concentrated leads. | `formal/Paired.lean`; formal developments referenced by `formal/obligations.json`; manuscript propositions. | Conditional algebraic identities and bounds on constructed records; no field validity. |
| Encounter rate, interaction regulation and individual experience inform ant task allocation; preregistration separates prospective tests from post hoc analysis. | Greene and Gordon (2007), DOI 10.1093/beheco/arl105; Pinter-Wollman et al. (2013), DOI 10.1016/j.anbehav.2013.05.012; Ravary et al. (2007), DOI 10.1016/j.cub.2007.06.047; Nosek et al. (2018), DOI 10.1073/pnas.1708274114. | Background motivation and methodological context; these sources do not validate the simulator or its quantitative estimates. |

All headline estimates retain the study, setting, direction of improvement, units, observation timing and paired sample size in the manuscript. The claims register does not turn synthetic estimates into field measurements.
