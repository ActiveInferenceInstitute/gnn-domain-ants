import FepSketches.finite_probability
import Mathlib.Tactic.NormNum

namespace Edition5.AntLabor

open FEP

/-- Projecting an exact-copy pair to the original label
    recovers its law for each state that generated the label. -/
theorem copied_label_recovers {Label : Type*} [Fintype Label] [DecidableEq Label]
    (signal : FiniteLaw Label) :
    (signal.map (fun label => (label, label))).map Prod.fst = signal := by
  rw [FiniteLaw.map_comp]
  apply FiniteLaw.ext_mass
  funext label
  exact FiniteLaw.map_id_mass signal label

/-- At cue two the one- and two-count scores straddle the authored trigger. -/
theorem quiet_duplicate_switch_crossing :
    (3 / 5 : ℝ) < 65 / 100 ∧ 65 / 100 ≤ 9 / 13 := by
  constructor <;> norm_num

#print axioms Edition5.AntLabor.copied_label_recovers
#print axioms Edition5.AntLabor.quiet_duplicate_switch_crossing

/-- An observed exact-copy pair has its parent's likelihood and hence
the same posterior for every state, conditional on positive evidence. -/
theorem copied_mark_preserves_posterior
    {State Mark : Type*} [Fintype State] [Fintype Mark]
    (prior : FiniteLaw State) (single : FiniteKernel State Mark)
    (duplicate : FiniteKernel State (Mark × Mark)) (label : Mark)
    (same : ∀ state, duplicate state (label, label) = single state label)
    (hs : 0 < single.predictive prior label)
    (hd : 0 < duplicate.predictive prior (label, label)) :
    duplicate.posterior prior (label, label) hd = single.posterior prior label hs := by
  have evidence : duplicate.predictive prior (label, label) = single.predictive prior label := by
    simp only [FiniteKernel.predictive_mass, same]
  apply FiniteLaw.ext_mass
  funext state
  change prior state * duplicate state (label, label) / duplicate.predictive prior (label, label) =
    prior state * single state label / single.predictive prior label
  rw [same, evidence]

/-- Serving up to capacity preserves each task's cumulative queue balance. -/
theorem queue_flow_conservation (queue arriving capacity : ℕ) :
    let served := min (queue + arriving) capacity
    let remainder := queue + arriving - served
    remainder + served = queue + arriving ∧ served ≤ capacity := by
  dsimp only
  have cap := min_le_right (queue + arriving) capacity
  have available := min_le_left (queue + arriving) capacity
  omega

#print axioms Edition5.AntLabor.copied_mark_preserves_posterior
#print axioms Edition5.AntLabor.queue_flow_conservation

end Edition5.AntLabor
