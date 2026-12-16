## Trail-mediated allocation following an obstruction

A persistent trail can direct workers toward a consistently rewarding route. After an obstruction, the same trail can encourage continued allocation to a route whose yield has declined. This study asks whether giving current route inspections weight alongside trail intensity reduces lost collection during a temporary obstruction. It models a foraging choice between two routes, with resource yield as the outcome rather than service of an internal task queue.

One route starts with higher expected yield, with its identity randomized by seed. At a fixed checkpoint its expected yield drops temporarily, allowing the alternative to become more productive. Standardized sentinel trips deposit a signal after each tick. For route $i$, the trail observed at the following tick follows

$$
\tau_{i,t+1} = \rho\tau_{i,t}+(1-\rho)y_{i,t},

$$

where $y_{i,t}$ is the route's expected resource yield and $\rho$ is the persistence of the previous trail. The policies can see the current trail and noisy inspection signals but have no access to true yield or the remaining duration of the disruption. The trail policy chooses the strongest trail. The inspection policy also weights the current noisy inspections. Both send the same fixed cohort and face the same obstruction and inspection errors.

The score is expected yield foregone relative to allocating the cohort to the more productive route each tick. The recovery score restricts this comparison to the first six ticks of the obstruction. Strong trail persistence should increase the interval during which a trail points toward the poorer route. An inspection signal should help most during that interval when the yield difference exceeds the error of an inspection. High inspection error could also cause unnecessary switching before or after the obstruction.

Standardized deposition holds trail history fixed across the comparisons. Natural trails change as recruited foragers take the route, which can create reinforcing feedback omitted here. Validation would randomly assign an obstruction to one of two otherwise matched food routes. Independent measurements would track trail strength, recent return loads, route traffic and time to renewed collection. Retention and inspection error would be estimated on separate trials. The held-out test would compare resource collection in the first six observation intervals and assess whether deposition feedback explains deviations from the prediction.
