# Exploratory sensitivity to a second assumption

This exercise reuses the 512 recorded labels for each study. We chose the alternative settings after the original analyses. These comparisons give no new independent replication or empirical validation. All parameters outside the two named controls remain at their registered stress values. Each row reports the average paired gain and its standard error. Positive gain favors the proposal. The interaction is the change in gain from the first row to the last under the alternative assumption minus the same change under the original assumption. We form both differences within each label before taking their mean and standard error.

Run from a trusted domain checkout with Python 3.14 or 3.15. Each command replays both contexts, compares the two original endpoint ledgers exactly and checks the complete exploratory output.

```sh
python3.15 -I -B exploratory/sensitivity.py . primary --check exploratory/primary.json
python3.15 -I -B exploratory/sensitivity.py . second --check exploratory/second.json
python3.15 -I -B exploratory/test_sensitivity.py
```

The diagnostic counts exact changes in generated state, released observation, the pair of complete policy outputs, the pair of scores and the oriented gain. A policy output may include probabilities, timing or an internal record alongside a physical decision. A matched label reuses the random stream, while a changed generator parameter can change which events consume it. The two contexts share labels, so subtracting marginal standard errors is invalid. The tables are descriptive. We made no correction for inspecting multiple cells.

## Study I

Does contact density matter as much after losing fewer active workers?

The proposal `calibrated_marks` competes with `equal_marks`. Gain is measured in task ticks plus deployment cost per tick. The two columns vary `removal`.

| `sparse` | Original 3, gain (SE) | Alternative 2, gain (SE) |
| --- | --- | --- |
| 0.15 | 0.060719 (0.0075203) | 0.31273 (0.018044) |
| 0.1825 | 0.062637 (0.0072095) | 0.32081 (0.017099) |
| 0.215 | 0.067322 (0.0064177) | 0.33151 (0.016198) |
| 0.2475 | 0.07151 (0.006263) | 0.35431 (0.016075) |
| 0.28 | 0.070284 (0.0061737) | 0.36098 (0.016758) |

The original endpoint change was 0.0095654 (0.0062502). The alternative change was 0.048252 (0.013702). Their paired interaction was **0.038686 (0.010148)** in the same units.

| Original context, first versus last row | Generated state | Observation | Policy output | Score | Gain | Strict preference reversal |
| --- | --- | --- | --- | --- | --- | --- |
| Labels changed out of 512 | 512 | 512 | 512 | 505 | 492 | 103 |

Restoring encounters helps more after two active workers are removed. With three removals the gain peaks at the penultimate rate, and 103 labels reverse the preferred policy between endpoints. The aggregate slope hides heterogeneity in task queues and available labor.

[Machine-readable grid](primary.json) · [Original protocol](../studies/primary/protocol.json) · [Source model](../studies/primary/operators.py) · [Independent generator and scoring](../studies/primary/validation.py)

## Study II

Does faster trail decay matter when private inspections are less reliable?

The proposal `inspection_blend` competes with `trail_following`. Gain is measured in resource units foregone per tick. The two columns vary `probe_noise`.

| `retention` | Original 0.12, gain (SE) | Alternative 0.25, gain (SE) |
| --- | --- | --- |
| 0.93 | 0.58374 (0.00095002) | 0.46346 (0.0031093) |
| 0.905 | 0.50334 (0.00086166) | 0.38605 (0.0030962) |
| 0.88 | 0.4601 (0.00080717) | 0.34772 (0.0031101) |
| 0.855 | 0.37167 (0.00074625) | 0.2634 (0.0030937) |
| 0.83 | 0.37218 (0.00071542) | 0.26986 (0.0030264) |

The original endpoint change was -0.21157 (0.00062619). The alternative change was -0.19359 (0.0017538). Their paired interaction was **0.017972 (0.0018912)** in the same units.

| Original context, first versus last row | Generated state | Observation | Policy output | Score | Gain | Strict preference reversal |
| --- | --- | --- | --- | --- | --- | --- |
| Labels changed out of 512 | 512 | 512 | 512 | 512 | 512 | 0 |

Faster decay reduces the value of blending inspections into trail following under both noise levels. The largest step toward faster decay produces a small rebound at the end of both profiles. The interaction concerns the benefit of inspecting, without identifying the physical decay rate of any real trail.

[Machine-readable grid](second.json) · [Original protocol](../studies/second/protocol.json) · [Source model](../studies/second/operators.py) · [Independent generator and scoring](../studies/second/validation.py)
