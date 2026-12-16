# Local evidence and reserve activation

## GNNSection
ActInfPOMDP

## GNNVersionAndFlags
GNN v1

## ModelName
Reserve labor after worker removal

## ModelAnnotation
A synchronous colony model with 24 workers initially distributed across two
service zones and a nest. Each service zone has one queue. Policies share a
fixed local view. Only the evaluator classifies inactivity and names the
removal intervention.

## StateSpaceBlock
z[3,type=int]
q[2,type=int]
s[2,type=int]
i[3,type=int]
e[2,type=int]
a[4,type=int]
D[2,type=float]

## Connections
D>s
s>e
q>e
z>e
e>a
a>z
a>q
i>z

## InitialParameterization
D=[0.8,0.2]
q=[0,0]

## Equations
z_axis=[brood,food,nest]
q_axis=[brood,food]
s_axis=[normal,high]
i_axis=[active,inactive,sham]
e_axis=[no_recent_effort,recent_effort]
a_axis=[wait,inspect,switch,persist]
q_next=q+arrivals-completed
completed=min(q+arrivals,available_persistent_workers)
odds=prior_odds*cue_likelihood_ratio*product_of_unique_encounter_likelihood_ratios

## Time
Dynamic
DiscreteTime
ModelTimeHorizon=120

## Footer
The S factor is the inferred policy's latent demand hypothesis. The simulator
generates task arrivals and queues and does not sample S as a hidden binary
label. The categorical cue has levels missing, zero, one, two and three.
Each tick finishes transitions, records views, selects actions, realizes
queue flow and updates effort. The intervention forks a shared snapshot at
tick 40. The worked task and zone axes and conservation bind to demand.py.
The odds and prior bind to encounters.py. The action and view bind to
allocation.py, the timing and forks bind to domain.py and the configuration.
