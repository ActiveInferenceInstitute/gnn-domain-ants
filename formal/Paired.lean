import Mathlib.Analysis.SpecialFunctions.Log.Basic
import FepSketches.finite_probability
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Linarith

namespace AntPaired

/-- A half-reliable mark has zero log-likelihood weight, regardless of its label. -/
theorem chance_mark_weight (label : ℝ) :
    label * Real.log ((1 / 2 : ℝ) / (1 - 1 / 2)) = 0 := by
  norm_num

/-- After one low-yield update, the remaining excess trail is scaled by retention. -/
theorem retained_trail_excess (retention old current : ℝ) :
    retention * old + (1 - retention) * current - current =
      retention * (old - current) := by
  ring

#print axioms chance_mark_weight
#print axioms retained_trail_excess

end AntPaired
