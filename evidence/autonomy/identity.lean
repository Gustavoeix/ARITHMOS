theorem result (w x y z : Int) : (((((x)^2) + ((y)^2)) * (((z)^2) + ((w)^2))) : Int) = ((((((x * z) - (y * w)))^2) + ((((x * w) + (y * z)))^2)) : Int) := by
  grind
#print axioms result
