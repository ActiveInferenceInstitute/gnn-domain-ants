# Reproducibility

## Environment and checks

Use Python 3.14 or 3.15 from the repository root and run the offline checks under both interpreters:

```sh
PYTHON=python3.15 sh run.sh check
PYTHON=python3.14 sh run.sh check
```

`sh run.sh quick` runs a reduced replay of the generative and historical studies against their committed evidence; `sh run.sh evidence` evaluates both environments and the earlier controls and regenerates the tracked evidence files. The build regenerates `data/measurements.json` with `scripts/register.py` and requires evidence, data and manuscript sources to match the committed files. `sh run.sh full` replays the controls and both paired studies. The exploratory grids are verified separately:

```sh
python3.15 -I -B exploratory/sensitivity.py . primary --check exploratory/primary.json
python3.15 -I -B exploratory/sensitivity.py . second --check exploratory/second.json
python3.15 -I -B exploratory/test_sensitivity.py
```

The manuscript figures are generated deterministically offline from the measured JSON with matplotlib, Pillow and PyYAML; for a standalone figure refresh use an interpreter that provides those packages, such as the pinned Template rendering environment, or run `sh run.sh paper` in the documented pinned Template checkout. The build recomputes evidence, checks that generated evidence, data and figures match the committed source, and validates PDF, web HTML and offline HTML before copying artifacts into `paper/`. The offline receipt is `paper/receipt.json`; it records page, figure, formal-block and numbered-equation inventories alongside source digests.

## Evidence file map

The file map in [@tbl:evidence-map] connects the reported claims to the local evidence records. All listed files are tracked in the repository and are regenerated or verified by the commands described in this section; no external network service is used.

| Evidence file | Role in the manuscript | Main scope |
|:---|:---|:---|
| `evidence/pilot.json` | Authored single-colony pilot fixture, panels 1 to 4 and microcase probabilities | One constructed colony and seed 17; no sampling interval |
| `evidence/robustness.json` | Four seeds and three regimes, panel 5 | Authored fixture perturbations; counts of feasible pairs |
| `evidence/extension.json` | Sixteen matched removal histories, panel 6 | Forced repeat probability in the authored fixture |
| `evidence/generative.json` | Generative source-tracing study, microcase, paired scores, recovery and contrast | Development 64 and held-out 128 worlds; synthetic lineage |
| `evidence/primary.json`, `evidence/second.json` | Historical paired study summaries and plans | 64 development and 128 per evaluation setting |
| `evidence/inference.json` | Posterior predictive probabilities, moments and stress-shift summaries | Historical paired records; prior shapes checked separately |
| `evidence/validation-summary.json` | Independent validation gains, shifts, recovery and diagnostics | 512 fresh labels per study and setting; second implementation |
| `evidence/public-summary.json` | Prospective replication gains, restoration, shifts and predictive summaries | 512 fresh paired labels per study shared across settings |
| `exploratory/primary.json`, `exploratory/second.json`, `exploratory/margins.json` | Two-assumption grids, interactions, changed-record counts and omission margins | Post hoc; reuse public labels; no independent replication |
| `evidence/domain-check.json` | Duplicate effort-label counterfactual and threshold crossing | One-decision synthetic channel |
| `evidence/report-market.json`, `evidence/acquisition.json`, `evidence/model-study.json` | Decision-theoretic pricing, optional sensing and earlier source-counting controls | Finite enumerated models and authored fixture |
| `formal/Domain.lean`, `formal/Paired.lean`, `formal/Integrated.lean`, `formal/ReportMarket.lean`, `formal/PaidRead.lean`, `formal/Validation.lean`, `formal/obligations.json`, `formal/integrated-obligations.json` | Conditional posterior, queue, threshold, trail-retention, decision-boundary, report-pricing and validation results | Constructed examples and stated assumptions; no field validation |
| `studies/primary/`, `studies/second/` | Protocols, designs, implementations, settings and validation scripts | Pinned study records and random draws |
: Evidence file map from reported claims to local records and their scope. {#tbl:evidence-map}

## Provenance and formal scope

The preassigned held-out contrast is displayed in [@fig:panel7], which subtracts the mean for packet counting from the mean for lineage within matched worlds and reports simulation credits per colony. The ordered ledgers retain ties and the scores of alternative policies. Apparent differences across the opening panels and this comparison may reflect different environments or different outcome definitions.

The versioned GNN reader [@gnnsoftware], ontology export [@ontologyvfive] and finite-law routines [@fepsoftware] are authenticated locally. The round-trip check binds the numerical settings and declared roles in `models/v2.gnn.md` to the experiment. A valid graph can still omit a causal dependency. The Lean modules in `formal/` state the assumptions of the mathematical results; their proofs cover the stated identities and implications, and `formal/obligations.json` and `formal/integrated-obligations.json` index the mathematical obligations and assumptions. Simulation accuracy, implementation fidelity and correspondence with observations require separate checks. A local rendering environment is required for the PDF build, and the separate proof environment is required only for the Lean checks.

The separate comparison of experiments [@blackwell1953] prices a degraded report for logarithmic prediction. Its units are nats; policy rankings under other losses require their own evaluation. The companion guide gives the derivations and separate proofs, and the implementation of each control remains in this repository. The domain counterfactual, report-market pricing and optional-sensing sweep are finite, conditional checks rather than empirical findings.

## Replaying paired studies and inference

The GNN graph binds parameters and routes observations, while Python operators implement the dynamics. For potential future readings the policy enforces timed access; a valid graph alone cannot establish that timing is correct. Run the two independent experiments with `sh run.sh validate --all`, or use `sh run.sh validate --all --quick` for a shorter replay. Use `sh run.sh study primary --backend jax` for a batched policy replay or `sh run.sh inference second --sample validation --backend rxinfer` for a fresh factor-graph fit. The study folders contain the protocol and random draw; the two validation ledgers and development diagnostics are stored separately.

The paired inference record `evidence/inference.json` preserves arm order, phase counts, predictive probabilities and seed-level shift summaries. Its shared implementation uses the Python standard library; the distribution includes separately audited JAX and RxInfer runs with their versions and numerical tolerances. Run `sh run.sh inference primary --sample historical`, repeat with `second`, and use `--sample validation` for the independent validation ledgers. The identities in `formal/Paired.lean` have a separate Lean check; implementation fidelity and empirical validity require additional evidence.

## Public protocol, registration and source access

The paper uses simulated observations. The original controls, independent validation and prospective replication have different draw records and must be analysed separately; results include ties and adverse comparisons. The DOI on the cover identifies this preprint, and the public repository retains a dated copy of the original reservation. The [public repository](https://github.com/ActiveInferenceInstitute/gnn-domain-ants) and the [source release](https://github.com/ActiveInferenceInstitute/gnn-domain-ants/tree/v2026.12.16) retain the earlier experiments with their own labels, protocols and numerical checks.

The [registration commit](https://github.com/ActiveInferenceInstitute/gnn-domain-ants/tree/c61eca1a7e117a92ab82aafc009e1199a947c4c8) fixes both prospective protocols before the public draw. Run `sh run.sh round verify --all` to regenerate the public paired ledgers, and select `--sample registered` for posterior inference. A separate JAX replay checks actions against the reference policy; RxInfer fits the decisive and conditional rates for each setting, and a conditional rate with no decisive outcomes retains its prior. Registration, analysis and implementation notes are recorded in `docs/registration.md` and `docs/release.md`, and the evolving claim register is `docs/claims.md`.

The `exploratory` directory records the post hoc additional analyses, and `formal/` records the local proof developments. The formal checks separate calculations on recorded scores from conditional statements proved in Lean. The earlier experiments retain their own labels, protocols and numerical checks. `sh run.sh check` also runs `reference.py --check` and the repository test suite; no test or gate was weakened for this revision.

## Authorship and AI assistance

Daniel Ari Friedman is the named author. Codex and Sol assisted with code, numerical analysis, formalization, literature review, figures and writing. This is a preprint. The computational checks do not constitute independent peer review. The manuscript reports synthetic simulations only, and the DOI metadata, review disclosure and scope boundaries are kept distinct from the public release record.
