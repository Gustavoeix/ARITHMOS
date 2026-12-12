def total : Nat → Int
  | 0 => 0
  | n+1 => total n + ((n:Int)+1)^5

theorem result (n : Nat) : (12:Int)*total n = (-1:Int)*(n:Int)^2 + (5:Int)*(n:Int)^4 + (6:Int)*(n:Int)^5 + (2:Int)*(n:Int)^6 := by
  induction n with
  | zero => decide
  | succ n ih =>
    rw [total, Int.natCast_succ]
    grind
#print axioms result
