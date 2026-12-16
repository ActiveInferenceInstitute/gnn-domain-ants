# Results

## Colony task scores and pressure recovery

On held-out colonies the lineage rule averages 111.98 credits, compared with 113.42 under packet counting and 125.16 when frequency provides no independent state information. The paired differences are −1.44 credits (standard error 1.73) and −13.18 credits (standard error 1.50), respectively. Development lineage-minus-packet cost is −0.45 credits (standard error 1.10). Against packet counting the result is compatible with a small difference in queue-and-movement cost despite a stronger change in demand recovery.

The lineage rule reduces held-out Brier loss from 0.19583 to 0.14712, a paired reduction of 0.04871 (standard error 0.00269). In the same worlds it averages 15.40 moves versus 15.83 for packet counting, while the policies complete 93.96 and 94.09 tasks. The average recorded work-rate recovery occurs at 3.74 ticks under lineage versus 3.70 under packet counting. The score improvement is not an increase in throughput or an acceleration of this recovery endpoint.

Shuffling task marks while preserving contacts raises the mean lineage score from 111.98 to 117.13, a paired difference of 5.15 credits (standard error 1.84) favoring intact labels. Under sham removal, lineage scores 78.20 credits. Removing active workers therefore increases mean cost under the lineage controller by 33.78 credits (standard error 3.94). The two arms share the complete checkpoint before the roster changes, and their mark-based Brier scores agree because the same marks drive the pressure likelihood.

In the exact-copy microcase three high packets from one source yield posterior 0.8 at a fair prior, exactly as one packet would. An independently checked queue starts with three waiting tasks, receives four, and retains two after five completions.

## Earlier removal and repeated-contact controls

The earlier single-queue and focused packet comparisons preserved explicit controls for removal and source duplication. The following panels report those earlier contrasts on their authored fixtures, using backlog rather than the combined score.


![Each bar counts matched series with unequal total backlog after removing active workers.](figures/panel-5.png){#fig:panel5 width=94% fig-alt="pairs with different backlog. Fixture 2, Rare cues 2, High demand 3."}

![Mean packet-minus-source backlog contrast after subtracting the sham contrast, across 16 matched removal histories.](figures/panel-6.png){#fig:panel6 width=94% fig-alt="task-ticks of backlog. 0 −2.375, 0.55 −3.5, 1 −29.688."}
