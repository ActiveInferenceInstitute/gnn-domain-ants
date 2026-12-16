# Scope of the Lean check

When both effort labels are possible, can a duplicate cause a switch without adding evidence?

The paper-specific module `Domain.lean` uses `FepSketches.finite_probability`. The checked declarations are `copied_label_recovers`, `quiet_duplicate_switch_crossing`.

The empirical scope of the executable check is narrower than a claim about real-world performance. This is a one-decision counterfactual channel with authored class-conditional labels. It neither generates colony trajectories nor calibrates actual encounter behavior.

## Reproduction

Run `python3 scripts/domain_check.py` from the repository root and compare `evidence/domain-check.json` to the committed version. Run `python3 -m unittest discover -s tests -p test_domain_check.py` for independent boundary cases.

For the earlier Lean 4.36 audit, use the original versioned release and its pinned dependencies. The new decision checks below require the separate Lean 4.37 packet.

## Terminal reports

`PaidRead.lean` proves the last-reading rule under Bayes logarithmic loss and the inclusion result for fixed plans. `ReportMarket.lean` prices a postprocessed report and a decoder supported on all possible truths. Its strict purchase condition compares with both the fine experiment and the option to skip. A zero threshold requires recoverability on prior support and calibration on occupied signals.

In `scripts/report_market.py` the fixed quarter-swap channel preserves any third label. Exact integer weights witness garbling. A rational separating payoff rules out reverse simulation for the tested pairs. The binary error comparison uses a different loss and is checked independently by summing the smaller joint mass in each report column. The log scores use floating point with a direct cross-entropy check. The Lean theorems do not certify those computations or the domain simulator.

## Integrated decision checks

[Two new arguments](Integrated.lean) accompany the paired experiments. The [source record](integrated-obligations.json) binds each claim to the model, parameters, intervention, evaluator and policy code.

- At a single queue update, assigning reserve capacity to a queue removes the smaller of its positive unmet load and the reserve. A switch pays at that tick only if this relief exceeds the relief forgone at the other queue plus the switching charge.
- Moving foragers from the poorer route to the richer one reduces one-interval regret by the number moved times the yield gap. Equal yields make different allocations score identically.

For a standalone numerical check, run the [boundary cases](https://github.com/ActiveInferenceInstitute/gnn-research/tree/main/formal/decision-check) from a matching research checkout. With the two repositories side by side, run this from the domain directory.

~~~sh
python3.15 -I -B ../gnn-research/formal/decision-check/controls.py .
~~~

Follow the packet instructions to compile the decision bridge and all domain modules. The statements are conditional reductions. The numerical cases test particular boundaries of the executable models.
