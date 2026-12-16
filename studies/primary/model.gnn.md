# Encounter quality and reserve activation

## GNNSection
ActInfPOMDP

## GNNVersionAndFlags
GNN v1

## ModelName
Encounter quality and reserve activation

## ModelAnnotation
Does calibrating contact marks improve reserve activation across encounter rates and worker removals? Weight origin marks by channel-specific log likelihood instead of counting them equally. Each node carries one structured episode. The score node is restricted to evaluation.

## StateSpaceBlock
task_demand[1,type=float]
encounter_marks[1,type=float]
reserve_assignment[1,type=float]
outcome[1,type=float]

## Connections
task_demand>encounter_marks
encounter_marks>reserve_assignment
reserve_assignment>outcome
task_demand>outcome

## InitialParameterization
ticks=24
checkpoint=7
persistence=0.81
contacts=12
sparse=0.28
dense=0.82
strong=0.85
weak_clean=0.73
weak_noisy=0.51
removal=2
deployment_cost=0.18

## Equations
encounter_marks=observe(task_demand)
reserve_assignment=decide(encounter_marks)
outcome=score(task_demand,reserve_assignment)

## Time
Dynamic
DiscreteTime
ModelTimeHorizon=1

## ActInfOntologyAnnotation
task_demand=HiddenState
encounter_marks=Observation
reserve_assignment=Action
outcome=Outcome

## Footer
The episode unfolds inside the declared operators. This graph describes the information available at their boundaries.
