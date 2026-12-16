# Trail allocation after route disruption

## GNNSection
ActInfPOMDP

## GNNVersionAndFlags
GNN v1

## ModelName
Trail allocation after route disruption

## ModelAnnotation
Can fresh inspections reduce the cost of following persistent trails when a route deteriorates? Blend persistent trail intensity with fresh private route inspections. Each node carries one structured episode. The score node is restricted to evaluation.

## StateSpaceBlock
route_yield[1,type=float]
route_signals[1,type=float]
forager_allocation[1,type=float]
outcome[1,type=float]

## Connections
route_yield>route_signals
route_signals>forager_allocation
forager_allocation>outcome
route_yield>outcome

## InitialParameterization
ticks=28
disruption=10
duration=8
foragers=5
advantaged=0.88
alternative=0.59
obstruction=0.45
retention=0.83
probe_noise=0.12
probe_weight=0.72

## Equations
route_signals=observe(route_yield)
forager_allocation=decide(route_signals)
outcome=score(route_yield,forager_allocation)

## Time
Dynamic
DiscreteTime
ModelTimeHorizon=1

## ActInfOntologyAnnotation
route_yield=HiddenState
route_signals=Observation
forager_allocation=Action
outcome=Outcome

## Footer
The episode unfolds inside the declared operators. This graph describes the information available at their boundaries.
