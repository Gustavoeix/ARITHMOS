namespace Arithmos

theorem combine (n a b : Nat) (ha : a ∣ n) (hb : b ∣ n) :
    Nat.lcm a b ∣ n := Nat.lcm_dvd ha hb

theorem weaken (n a b : Nat) (ha : a ∣ n) (hb : b ∣ a) :
    b ∣ n := Nat.dvd_trans hb ha

end Arithmos
