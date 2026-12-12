namespace Arithmos

/-- A representable jump reduces an infinite progression to its initial block. -/
theorem progression_iff (a b c s m : Nat) (pos : 0 < m)
    (jump : ∃ u v : Nat, a*u + b*v = s*m) :
    (∀ n : Nat, ∃ x y : Nat, a*x + b*y = c + s*n) ↔
    (∀ r : Nat, r < m → ∃ x y : Nat, a*x + b*y = c + s*r) := by
  constructor
  · exact fun h r _ => h r
  intro bases n
  obtain ⟨u,v,hj⟩ := jump
  obtain ⟨x,y,hb⟩ := bases (n % m) (Nat.mod_lt n pos)
  refine ⟨x + u*(n/m), y + v*(n/m), ?_⟩
  calc
    _ = (a*x + b*y) + (a*u + b*v)*(n/m) := by
      simp only [Nat.mul_add, Nat.add_mul, Nat.mul_assoc]
      ac_rfl
    _ = c + s*(n % m + m*(n/m)) := by
      rw [hb, hj, Nat.mul_add, Nat.mul_assoc, Nat.add_assoc]
    _ = c + s*n := by rw [Nat.mod_add_div]

end Arithmos
