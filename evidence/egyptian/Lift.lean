theorem result (k : Nat) : ∃ x y z : Nat, 0 < x ∧ 0 < y ∧ 0 < z ∧
    4*x*y*z = (1188*k+589)*(x*y+x*z+y*z) := by
  refine ⟨(154 + 297*k), (3360 + 13256*k + 13068*k*k), (21769440 + 129794104*k + 257896980*k*k + 170772624*k*k*k), ?_, ?_, ?_, ?_⟩
  · omega
  · omega
  · omega
  · grind
#print axioms result
