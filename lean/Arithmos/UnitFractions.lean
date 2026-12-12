namespace Arithmos

/-- Cleared equation with strictly positive denominators. -/
def HasSplit (n : Nat) : Prop :=
  ∃ x y z : Nat, 0 < x ∧ 0 < y ∧ 0 < z ∧ 4*x*y*z = n*(x*y+x*z+y*z)

theorem scale_split {n d : Nat} (hd : 0 < d) (h : HasSplit n) : HasSplit (n*d) := by
  obtain ⟨x,y,z,hx,hy,hz,e⟩ := h
  refine ⟨x*d,y*d,z*d,Nat.mul_pos hx hd,Nat.mul_pos hy hd,Nat.mul_pos hz hd,?_⟩
  calc
    _ = (4*x*y*z)*(d*d*d) := by ac_rfl
    _ = _ := by
      rw [e]
      simp only [Nat.mul_add, Nat.add_mul]
      ac_rfl

/-- Restrict an open search to numbers without nontrivial proper divisors. -/
theorem split_reduction
    (prime_case : ∀ n : Nat, 2 ≤ n → (∀ m : Nat, 2 ≤ m → m < n → ¬ m ∣ n) → HasSplit n)
    (n : Nat) (hn : 2 ≤ n) : HasSplit n := by
  induction n using Nat.strongRecOn
  rename_i n ih
  by_cases h : ∃ m : Nat, 2 ≤ m ∧ m < n ∧ m ∣ n
  · obtain ⟨m,hm,lt,d,he⟩ := h
    have hd : 0 < d := by
      by_cases zero : d = 0
      · simp [zero] at he
        omega
      · omega
    rw [he]
    exact scale_split hd (ih m lt hm)
  · exact prime_case n hn (fun m hm lt dvd => h ⟨m,hm,lt,dvd⟩)

end Arithmos
