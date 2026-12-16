# Reserve activation

## GNNSection
ActInfPOMDP

## GNNVersionAndFlags
GNN v1

## ModelName
Reserve activation / two-step observation control

## ModelAnnotation
Binary state in order [Unmet work, Sufficient workers]. Readings in order [High encounter rate, Low encounter rate].
An encounter count is a noisy local signal. It does not identify a reserve worker.
Synthetic passive control with a single no-op action. No policy optimization.
Condition on observation zero, predict one step and condition on observation one.

## StateSpaceBlock
s[2,type=float]
o[2,type=int]
u[1,type=int]
A[2,2,type=float]
B[2,2,1,type=float]
C[2,type=float]
D[2,type=float]
t[1,type=int]

## Connections
D>s
s-A
A-o
s-B
u>B

## InitialParameterization
prior_yes=0.4
emission_yes=0.78
emission_no=0.22
stay_yes=0.87
enter_yes=0.18

## Equations
D = [prior_yes,1-prior_yes]
A[0,:] = [emission_yes,emission_no]
A[1,:] = 1 - A[0,:]
B[0,:,0] = [stay_yes,enter_yes]
B[1,:,0] = 1 - B[0,:,0]
C = log([0.5,0.5])
q0 = normalize(A[0,:] * D)
predicted = B[:,:,0] @ q0
q1 = normalize(A[1,:] * predicted)

## Time
Dynamic
DiscreteTime
ModelTimeHorizon=2

## ActInfOntologyAnnotation
s=HiddenState
o=Observation
u=Action
A=LikelihoodMatrix
B=TransitionMatrix
C=LogPreferenceVector
D=PriorOverHiddenStates
t=Time

## Footer
Scalar inputs are parsed from this file. reference.py implements the equations.
All coefficients are illustrative. No empirical data or fitted observations.
