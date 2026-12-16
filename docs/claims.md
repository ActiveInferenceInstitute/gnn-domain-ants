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
