import FepSketches.finite_probability
import Mathlib.Tactic.Ring

namespace ValidationAnts

theorem reflected_service (arrive queue capacity : ℕ) :
    (queue + arrive - capacity) + min capacity (queue + arrive) = queue + arrive := by
  omega

#print axioms reflected_service

theorem lost_yield_nonnegative (best obtained : ℝ) (h : obtained ≤ best) :
    0 ≤ best - obtained := by
  exact sub_nonneg.mpr h

#print axioms lost_yield_nonnegative

end ValidationAnts
