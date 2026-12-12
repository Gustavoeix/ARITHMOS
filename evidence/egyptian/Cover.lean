def Good (n : Nat) : Prop :=
  (∃ x y z : Nat, 0 < x ∧ 0 < y ∧ 0 < z ∧ 4*x*y*z = n*(x*y+x*z+y*z)) ∨
  ([1, 169, 289, 361, 529, 841, 961, 1201, 1369, 1681, 1849, 2041, 2209, 2521, 2641, 2689, 2809, 3361, 3481, 3529, 3721, 4321, 4489, 5041, 5161, 5329, 5569, 6001, 6169, 6241, 6889, 7561, 7681, 7921, 8089, 8761] : List Nat).contains (n % 9240) = true
theorem case_4_2 (k : Nat) : Good (4*k+2) := by
  apply Or.inl
  refine ⟨(1 + 1*k), (2 + 6*k + 4*k*k), (2 + 6*k + 4*k*k), ?_, ?_, ?_, ?_⟩
  · omega
  · omega
  · omega
  · grind
theorem case_4_3 (k : Nat) : Good (4*k+3) := by
  apply Or.inl
  refine ⟨(1 + 1*k), (6 + 14*k + 8*k*k), (6 + 14*k + 8*k*k), ?_, ?_, ?_, ?_⟩
  · omega
  · omega
  · omega
  · grind
theorem case_4_4 (k : Nat) : Good (4*k+4) := by
  apply Or.inl
  refine ⟨(3 + 1*k), (3 + 4*k + 1*k*k), (3 + 4*k + 1*k*k), ?_, ?_, ?_, ?_⟩
  · omega
  · omega
  · omega
  · grind
theorem case_12_5 (k : Nat) : Good (12*k+5) := by
  apply Or.inl
  refine ⟨(2 + 3*k), (5 + 17*k + 12*k*k), (10 + 49*k + 75*k*k + 36*k*k*k), ?_, ?_, ?_, ?_⟩
  · omega
  · omega
  · omega
  · grind
theorem case_12_9 (k : Nat) : Good (12*k+9) := by
  apply Or.inl
  refine ⟨(3 + 3*k), (18 + 42*k + 24*k*k), (18 + 42*k + 24*k*k), ?_, ?_, ?_, ?_⟩
  · omega
  · omega
  · omega
  · grind
theorem case_24_13 (k : Nat) : Good (24*k+13) := by
  apply Or.inl
  refine ⟨(4 + 6*k), (52 + 174*k + 144*k*k), (26 + 87*k + 72*k*k), ?_, ?_, ?_, ?_⟩
  · omega
  · omega
  · omega
  · grind
theorem case_120_25 (k : Nat) : Good (120*k+25) := by
  apply Or.inl
  refine ⟨(10 + 30*k), (50 + 390*k + 720*k*k), (25 + 195*k + 360*k*k), ?_, ?_, ?_, ?_⟩
  · omega
  · omega
  · omega
  · grind
theorem case_840_49 (k : Nat) : Good (840*k+49) := by
  apply Or.inl
  refine ⟨(14 + 210*k), (196 + 6300*k + 50400*k*k), (196 + 6300*k + 50400*k*k), ?_, ?_, ?_, ?_⟩
  · omega
  · omega
  · omega
  · grind
theorem case_9240_169 (k : Nat) : Good (9240*k+169) := by
  apply Or.inr
  rw [show (9240*k+169) % 9240 = 169 by omega]
  decide
theorem case_9240_1009 (k : Nat) : Good (9240*k+1009) := by
  apply Or.inl
  refine ⟨(255 + 2310*k), (24216 + 433650*k + 1940400*k*k), (686120 + 18502190*k + 166281500*k*k + 498036000*k*k*k), ?_, ?_, ?_, ?_⟩
  · omega
  · omega
  · omega
  · grind
theorem case_9240_1849 (k : Nat) : Good (9240*k+1849) := by
  apply Or.inr
  rw [show (9240*k+1849) % 9240 = 1849 by omega]
  decide
theorem case_9240_2689 (k : Nat) : Good (9240*k+2689) := by
  apply Or.inr
  rw [show (9240*k+2689) % 9240 = 2689 by omega]
  decide
theorem case_9240_3529 (k : Nat) : Good (9240*k+3529) := by
  apply Or.inr
  rw [show (9240*k+3529) % 9240 = 3529 by omega]
  decide
theorem case_9240_4369 (k : Nat) : Good (9240*k+4369) := by
  apply Or.inl
  refine ⟨(1095 + 2310*k), (436900 + 1841490*k + 1940400*k*k), (95681100 + 605134110*k + 1275715980*k*k + 896464800*k*k*k), ?_, ?_, ?_, ?_⟩
  · omega
  · omega
  · omega
  · grind
theorem case_9240_5209 (k : Nat) : Good (9240*k+5209) := by
  apply Or.inl
  refine ⟨(1305 + 2310*k), (625080 + 2202690*k + 1940400*k*k), (54381960 + 287896350*k + 508029060*k*k + 298821600*k*k*k), ?_, ?_, ?_, ?_⟩
  · omega
  · omega
  · omega
  · grind
theorem case_9240_6049 (k : Nat) : Good (9240*k+6049) := by
  apply Or.inl
  refine ⟨(1515 + 2310*k), (846860 + 2563890*k + 1940400*k*k), (51319716 + 233621598*k + 354491676*k*k + 179292960*k*k*k), ?_, ?_, ?_, ?_⟩
  · omega
  · omega
  · omega
  · grind
theorem case_9240_6889 (k : Nat) : Good (9240*k+6889) := by
  apply Or.inr
  rw [show (9240*k+6889) % 9240 = 6889 by omega]
  decide
theorem case_9240_7729 (k : Nat) : Good (9240*k+7729) := by
  apply Or.inl
  refine ⟨(1936 + 2310*k), (998976 + 2384536*k + 1422960*k*k), (701916864 + 2514601544*k + 3002833680*k*k + 1195286400*k*k*k), ?_, ?_, ?_, ?_⟩
  · omega
  · omega
  · omega
  · grind
theorem case_9240_8569 (k : Nat) : Good (9240*k+8569) := by
  apply Or.inl
  refine ⟨(2145 + 2310*k), (3341910 + 7202580*k + 3880800*k*k), (3341910 + 7202580*k + 3880800*k*k), ?_, ?_, ?_, ?_⟩
  · omega
  · omega
  · omega
  · grind
theorem case_840_169 (k : Nat) : Good (840*k+169) := by
  by_cases h0 : k % 11 = 0
  · rw [show 840*k+169 = 9240*(k/11)+169 by omega]
    exact case_9240_169 (k/11)
  by_cases h1 : k % 11 = 1
  · rw [show 840*k+169 = 9240*(k/11)+1009 by omega]
    exact case_9240_1009 (k/11)
  by_cases h2 : k % 11 = 2
  · rw [show 840*k+169 = 9240*(k/11)+1849 by omega]
    exact case_9240_1849 (k/11)
  by_cases h3 : k % 11 = 3
  · rw [show 840*k+169 = 9240*(k/11)+2689 by omega]
    exact case_9240_2689 (k/11)
  by_cases h4 : k % 11 = 4
  · rw [show 840*k+169 = 9240*(k/11)+3529 by omega]
    exact case_9240_3529 (k/11)
  by_cases h5 : k % 11 = 5
  · rw [show 840*k+169 = 9240*(k/11)+4369 by omega]
    exact case_9240_4369 (k/11)
  by_cases h6 : k % 11 = 6
  · rw [show 840*k+169 = 9240*(k/11)+5209 by omega]
    exact case_9240_5209 (k/11)
  by_cases h7 : k % 11 = 7
  · rw [show 840*k+169 = 9240*(k/11)+6049 by omega]
    exact case_9240_6049 (k/11)
  by_cases h8 : k % 11 = 8
  · rw [show 840*k+169 = 9240*(k/11)+6889 by omega]
    exact case_9240_6889 (k/11)
  by_cases h9 : k % 11 = 9
  · rw [show 840*k+169 = 9240*(k/11)+7729 by omega]
    exact case_9240_7729 (k/11)
  rw [show 840*k+169 = 9240*(k/11)+8569 by omega]
  exact case_9240_8569 (k/11)
theorem case_9240_289 (k : Nat) : Good (9240*k+289) := by
  apply Or.inr
  rw [show (9240*k+289) % 9240 = 289 by omega]
  decide
theorem case_9240_1129 (k : Nat) : Good (9240*k+1129) := by
  apply Or.inl
  refine ⟨(286 + 2310*k), (21736 + 351736*k + 1422960*k*k), (2230904 + 54359144*k + 441505680*k*k + 1195286400*k*k*k), ?_, ?_, ?_, ?_⟩
  · omega
  · omega
  · omega
  · grind
theorem case_9240_1969 (k : Nat) : Good (9240*k+1969) := by
  apply Or.inl
  refine ⟨(495 + 2310*k), (177210 + 1658580*k + 3880800*k*k), (177210 + 1658580*k + 3880800*k*k), ?_, ?_, ?_, ?_⟩
  · omega
  · omega
  · omega
  · grind
theorem case_9240_2809 (k : Nat) : Good (9240*k+2809) := by
  apply Or.inr
  rw [show (9240*k+2809) % 9240 = 2809 by omega]
  decide
theorem case_9240_3649 (k : Nat) : Good (9240*k+3649) := by
  apply Or.inl
  refine ⟨(915 + 2310*k), (306516 + 1542450*k + 1940400*k*k), (31162460 + 235488190*k + 593169500*k*k + 498036000*k*k*k), ?_, ?_, ?_, ?_⟩
  · omega
  · omega
  · omega
  · grind
theorem case_9240_4489 (k : Nat) : Good (9240*k+4489) := by
  apply Or.inr
  rw [show (9240*k+4489) % 9240 = 4489 by omega]
  decide
theorem case_9240_5329 (k : Nat) : Good (9240*k+5329) := by
  apply Or.inr
  rw [show (9240*k+5329) % 9240 = 5329 by omega]
  decide
theorem case_9240_6169 (k : Nat) : Good (9240*k+6169) := by
  apply Or.inr
  rw [show (9240*k+6169) % 9240 = 6169 by omega]
  decide
theorem case_9240_7009 (k : Nat) : Good (9240*k+7009) := by
  apply Or.inl
  refine ⟨(1755 + 2310*k), (1121440 + 2950290*k + 1940400*k*k), (393625440 + 1553657070*k + 2044114380*k*k + 896464800*k*k*k), ?_, ?_, ?_, ?_⟩
  · omega
  · omega
  · omega
  · grind
theorem case_9240_7849 (k : Nat) : Good (9240*k+7849) := by
  apply Or.inl
  refine ⟨(1965 + 2310*k), (1412820 + 3311490*k + 1940400*k*k), (185079420 + 651379470*k + 764161860*k*k + 298821600*k*k*k), ?_, ?_, ?_, ?_⟩
  · omega
  · omega
  · omega
  · grind
theorem case_9240_8689 (k : Nat) : Good (9240*k+8689) := by
  apply Or.inl
  refine ⟨(2175 + 2310*k), (1737800 + 3672690*k + 1940400*k*k), (151188600 + 480096750*k + 508171356*k*k + 179292960*k*k*k), ?_, ?_, ?_, ?_⟩
  · omega
  · omega
  · omega
  · grind
theorem case_840_289 (k : Nat) : Good (840*k+289) := by
  by_cases h0 : k % 11 = 0
  · rw [show 840*k+289 = 9240*(k/11)+289 by omega]
    exact case_9240_289 (k/11)
  by_cases h1 : k % 11 = 1
  · rw [show 840*k+289 = 9240*(k/11)+1129 by omega]
    exact case_9240_1129 (k/11)
  by_cases h2 : k % 11 = 2
  · rw [show 840*k+289 = 9240*(k/11)+1969 by omega]
    exact case_9240_1969 (k/11)
  by_cases h3 : k % 11 = 3
  · rw [show 840*k+289 = 9240*(k/11)+2809 by omega]
    exact case_9240_2809 (k/11)
  by_cases h4 : k % 11 = 4
  · rw [show 840*k+289 = 9240*(k/11)+3649 by omega]
    exact case_9240_3649 (k/11)
  by_cases h5 : k % 11 = 5
  · rw [show 840*k+289 = 9240*(k/11)+4489 by omega]
    exact case_9240_4489 (k/11)
  by_cases h6 : k % 11 = 6
  · rw [show 840*k+289 = 9240*(k/11)+5329 by omega]
    exact case_9240_5329 (k/11)
  by_cases h7 : k % 11 = 7
  · rw [show 840*k+289 = 9240*(k/11)+6169 by omega]
    exact case_9240_6169 (k/11)
  by_cases h8 : k % 11 = 8
  · rw [show 840*k+289 = 9240*(k/11)+7009 by omega]
    exact case_9240_7009 (k/11)
  by_cases h9 : k % 11 = 9
  · rw [show 840*k+289 = 9240*(k/11)+7849 by omega]
    exact case_9240_7849 (k/11)
  rw [show 840*k+289 = 9240*(k/11)+8689 by omega]
  exact case_9240_8689 (k/11)
theorem case_840_409 (k : Nat) : Good (840*k+409) := by
  apply Or.inl
  refine ⟨(104 + 210*k), (6135 + 24870*k + 25200*k*k), (638040 + 3874830*k + 7843500*k*k + 5292000*k*k*k), ?_, ?_, ?_, ?_⟩
  · omega
  · omega
  · omega
  · grind
theorem case_9240_529 (k : Nat) : Good (9240*k+529) := by
  apply Or.inr
  rw [show (9240*k+529) % 9240 = 529 by omega]
  decide
theorem case_9240_1369 (k : Nat) : Good (9240*k+1369) := by
  apply Or.inr
  rw [show (9240*k+1369) % 9240 = 1369 by omega]
  decide
theorem case_9240_2209 (k : Nat) : Good (9240*k+2209) := by
  apply Or.inr
  rw [show (9240*k+2209) % 9240 = 2209 by omega]
  decide
theorem case_9240_3049 (k : Nat) : Good (9240*k+3049) := by
  apply Or.inl
  refine ⟨(765 + 2310*k), (213430 + 1287090*k + 1940400*k*k), (32654790 + 295529430*k + 891516780*k*k + 896464800*k*k*k), ?_, ?_, ?_, ?_⟩
  · omega
  · omega
  · omega
  · grind
theorem case_9240_3889 (k : Nat) : Good (9240*k+3889) := by
  apply Or.inl
  refine ⟨(975 + 2310*k), (350010 + 1648290*k + 1940400*k*k), (22750650 + 161040390*k + 379962660*k*k + 298821600*k*k*k), ?_, ?_, ?_, ?_⟩
  · omega
  · omega
  · omega
  · grind
theorem case_9240_4729 (k : Nat) : Good (9240*k+4729) := by
  apply Or.inl
  refine ⟨(1185 + 2310*k), (520190 + 2009490*k + 1940400*k*k), (24657006 + 143315382*k + 277651836*k*k + 179292960*k*k*k), ?_, ?_, ?_, ?_⟩
  · omega
  · omega
  · omega
  · grind
theorem case_9240_5569 (k : Nat) : Good (9240*k+5569) := by
  apply Or.inr
  rw [show (9240*k+5569) % 9240 = 5569 by omega]
  decide
theorem case_9240_6409 (k : Nat) : Good (9240*k+6409) := by
  apply Or.inl
  refine ⟨(1606 + 2310*k), (687368 + 1977976*k + 1422960*k*k), (400485592 + 1729829864*k + 2490568080*k*k + 1195286400*k*k*k), ?_, ?_, ?_, ?_⟩
  · omega
  · omega
  · omega
  · grind
theorem case_9240_7249 (k : Nat) : Good (9240*k+7249) := by
  apply Or.inl
  refine ⟨(1815 + 2310*k), (2392170 + 6093780*k + 3880800*k*k), (2392170 + 6093780*k + 3880800*k*k), ?_, ?_, ?_, ?_⟩
  · omega
  · omega
  · omega
  · grind
theorem case_9240_8089 (k : Nat) : Good (9240*k+8089) := by
  apply Or.inr
  rw [show (9240*k+8089) % 9240 = 8089 by omega]
  decide
theorem case_9240_8929 (k : Nat) : Good (9240*k+8929) := by
  apply Or.inl
  refine ⟨(2235 + 2310*k), (1821516 + 3760050*k + 1940400*k*k), (452343140 + 1401268190*k + 1446945500*k*k + 498036000*k*k*k), ?_, ?_, ?_, ?_⟩
  · omega
  · omega
  · omega
  · grind
theorem case_840_529 (k : Nat) : Good (840*k+529) := by
  by_cases h0 : k % 11 = 0
  · rw [show 840*k+529 = 9240*(k/11)+529 by omega]
    exact case_9240_529 (k/11)
  by_cases h1 : k % 11 = 1
  · rw [show 840*k+529 = 9240*(k/11)+1369 by omega]
    exact case_9240_1369 (k/11)
  by_cases h2 : k % 11 = 2
  · rw [show 840*k+529 = 9240*(k/11)+2209 by omega]
    exact case_9240_2209 (k/11)
  by_cases h3 : k % 11 = 3
  · rw [show 840*k+529 = 9240*(k/11)+3049 by omega]
    exact case_9240_3049 (k/11)
  by_cases h4 : k % 11 = 4
  · rw [show 840*k+529 = 9240*(k/11)+3889 by omega]
    exact case_9240_3889 (k/11)
  by_cases h5 : k % 11 = 5
  · rw [show 840*k+529 = 9240*(k/11)+4729 by omega]
    exact case_9240_4729 (k/11)
  by_cases h6 : k % 11 = 6
  · rw [show 840*k+529 = 9240*(k/11)+5569 by omega]
    exact case_9240_5569 (k/11)
  by_cases h7 : k % 11 = 7
  · rw [show 840*k+529 = 9240*(k/11)+6409 by omega]
    exact case_9240_6409 (k/11)
  by_cases h8 : k % 11 = 8
  · rw [show 840*k+529 = 9240*(k/11)+7249 by omega]
    exact case_9240_7249 (k/11)
  by_cases h9 : k % 11 = 9
  · rw [show 840*k+529 = 9240*(k/11)+8089 by omega]
    exact case_9240_8089 (k/11)
  rw [show 840*k+529 = 9240*(k/11)+8929 by omega]
  exact case_9240_8929 (k/11)
theorem case_840_649 (k : Nat) : Good (840*k+649) := by
  apply Or.inl
  refine ⟨(164 + 210*k), (15576 + 39630*k + 25200*k*k), (638616 + 2442570*k + 3113775*k*k + 1323000*k*k*k), ?_, ?_, ?_, ?_⟩
  · omega
  · omega
  · omega
  · grind
theorem case_840_769 (k : Nat) : Good (840*k+769) := by
  apply Or.inl
  refine ⟨(196 + 210*k), (10766 + 22526*k + 11760*k*k), (150724 + 476854*k + 502530*k*k + 176400*k*k*k), ?_, ?_, ?_, ?_⟩
  · omega
  · omega
  · omega
  · grind
theorem case_120_49 (k : Nat) : Good (120*k+49) := by
  by_cases h0 : k % 7 = 0
  · rw [show 120*k+49 = 840*(k/7)+49 by omega]
    exact case_840_49 (k/7)
  by_cases h1 : k % 7 = 1
  · rw [show 120*k+49 = 840*(k/7)+169 by omega]
    exact case_840_169 (k/7)
  by_cases h2 : k % 7 = 2
  · rw [show 120*k+49 = 840*(k/7)+289 by omega]
    exact case_840_289 (k/7)
  by_cases h3 : k % 7 = 3
  · rw [show 120*k+49 = 840*(k/7)+409 by omega]
    exact case_840_409 (k/7)
  by_cases h4 : k % 7 = 4
  · rw [show 120*k+49 = 840*(k/7)+529 by omega]
    exact case_840_529 (k/7)
  by_cases h5 : k % 7 = 5
  · rw [show 120*k+49 = 840*(k/7)+649 by omega]
    exact case_840_649 (k/7)
  rw [show 120*k+49 = 840*(k/7)+769 by omega]
  exact case_840_769 (k/7)
theorem case_120_73 (k : Nat) : Good (120*k+73) := by
  apply Or.inl
  refine ⟨(20 + 30*k), (730 + 2295*k + 1800*k*k), (292 + 918*k + 720*k*k), ?_, ?_, ?_, ?_⟩
  · omega
  · omega
  · omega
  · grind
theorem case_120_97 (k : Nat) : Good (120*k+97) := by
  apply Or.inl
  refine ⟨(25 + 30*k), (4850 + 11820*k + 7200*k*k), (970 + 2364*k + 1440*k*k), ?_, ?_, ?_, ?_⟩
  · omega
  · omega
  · omega
  · grind
theorem case_9240_121 (k : Nat) : Good (9240*k+121) := by
  apply Or.inl
  refine ⟨(33 + 2310*k), (726 + 106260*k + 3880800*k*k), (726 + 106260*k + 3880800*k*k), ?_, ?_, ?_, ?_⟩
  · omega
  · omega
  · omega
  · grind
theorem case_9240_961 (k : Nat) : Good (9240*k+961) := by
  apply Or.inr
  rw [show (9240*k+961) % 9240 = 961 by omega]
  decide
theorem case_9240_1801 (k : Nat) : Good (9240*k+1801) := by
  apply Or.inl
  refine ⟨(453 + 2310*k), (75642 + 766290*k + 1940400*k*k), (3807314 + 57984710*k + 294347900*k*k + 498036000*k*k*k), ?_, ?_, ?_, ?_⟩
  · omega
  · omega
  · omega
  · grind
theorem case_9240_2641 (k : Nat) : Good (9240*k+2641) := by
  apply Or.inr
  rw [show (9240*k+2641) % 9240 = 2641 by omega]
  decide
theorem case_9240_3481 (k : Nat) : Good (9240*k+3481) := by
  apply Or.inr
  rw [show (9240*k+3481) % 9240 = 3481 by omega]
  decide
theorem case_9240_4321 (k : Nat) : Good (9240*k+4321) := by
  apply Or.inr
  rw [show (9240*k+4321) % 9240 = 4321 by omega]
  decide
theorem case_9240_5161 (k : Nat) : Good (9240*k+5161) := by
  apply Or.inr
  rw [show (9240*k+5161) % 9240 = 5161 by omega]
  decide
theorem case_9240_6001 (k : Nat) : Good (9240*k+6001) := by
  apply Or.inr
  rw [show (9240*k+6001) % 9240 = 6001 by omega]
  decide
theorem case_9240_6841 (k : Nat) : Good (9240*k+6841) := by
  apply Or.inl
  refine ⟨(1713 + 2310*k), (1067196 + 2878050*k + 1940400*k*k), (609368916 + 2465107470*k + 3324066900*k*k + 1494108000*k*k*k), ?_, ?_, ?_, ?_⟩
  · omega
  · omega
  · omega
  · grind
theorem case_9240_7681 (k : Nat) : Good (9240*k+7681) := by
  apply Or.inr
  rw [show (9240*k+7681) % 9240 = 7681 by omega]
  decide
theorem case_9240_8521 (k : Nat) : Good (9240*k+8521) := by
  apply Or.inl
  refine ⟨(2134 + 2310*k), (1218503 + 2633554*k + 1422960*k*k), (236389582 + 766795106*k + 829100580*k*k + 298821600*k*k*k), ?_, ?_, ?_, ?_⟩
  · omega
  · omega
  · omega
  · grind
theorem case_840_121 (k : Nat) : Good (840*k+121) := by
  by_cases h0 : k % 11 = 0
  · rw [show 840*k+121 = 9240*(k/11)+121 by omega]
    exact case_9240_121 (k/11)
  by_cases h1 : k % 11 = 1
  · rw [show 840*k+121 = 9240*(k/11)+961 by omega]
    exact case_9240_961 (k/11)
  by_cases h2 : k % 11 = 2
  · rw [show 840*k+121 = 9240*(k/11)+1801 by omega]
    exact case_9240_1801 (k/11)
  by_cases h3 : k % 11 = 3
  · rw [show 840*k+121 = 9240*(k/11)+2641 by omega]
    exact case_9240_2641 (k/11)
  by_cases h4 : k % 11 = 4
  · rw [show 840*k+121 = 9240*(k/11)+3481 by omega]
    exact case_9240_3481 (k/11)
  by_cases h5 : k % 11 = 5
  · rw [show 840*k+121 = 9240*(k/11)+4321 by omega]
    exact case_9240_4321 (k/11)
  by_cases h6 : k % 11 = 6
  · rw [show 840*k+121 = 9240*(k/11)+5161 by omega]
    exact case_9240_5161 (k/11)
  by_cases h7 : k % 11 = 7
  · rw [show 840*k+121 = 9240*(k/11)+6001 by omega]
    exact case_9240_6001 (k/11)
  by_cases h8 : k % 11 = 8
  · rw [show 840*k+121 = 9240*(k/11)+6841 by omega]
    exact case_9240_6841 (k/11)
  by_cases h9 : k % 11 = 9
  · rw [show 840*k+121 = 9240*(k/11)+7681 by omega]
    exact case_9240_7681 (k/11)
  rw [show 840*k+121 = 9240*(k/11)+8521 by omega]
  exact case_9240_8521 (k/11)
theorem case_840_241 (k : Nat) : Good (840*k+241) := by
  apply Or.inl
  refine ⟨(62 + 210*k), (2169 + 14790*k + 25200*k*k), (134478 + 1372470*k + 4668300*k*k + 5292000*k*k*k), ?_, ?_, ?_, ?_⟩
  · omega
  · omega
  · omega
  · grind
theorem case_9240_361 (k : Nat) : Good (9240*k+361) := by
  apply Or.inr
  rw [show (9240*k+361) % 9240 = 361 by omega]
  decide
theorem case_9240_1201 (k : Nat) : Good (9240*k+1201) := by
  apply Or.inr
  rw [show (9240*k+1201) % 9240 = 1201 by omega]
  decide
theorem case_9240_2041 (k : Nat) : Good (9240*k+2041) := by
  apply Or.inr
  rw [show (9240*k+2041) % 9240 = 2041 by omega]
  decide
theorem case_9240_2881 (k : Nat) : Good (9240*k+2881) := by
  apply Or.inl
  refine ⟨(723 + 2310*k), (190146 + 1214850*k + 1940400*k*k), (45825186 + 439191270*k + 1403070900*k*k + 1494108000*k*k*k), ?_, ?_, ?_, ?_⟩
  · omega
  · omega
  · omega
  · grind
theorem case_9240_3721 (k : Nat) : Good (9240*k+3721) := by
  apply Or.inr
  rw [show (9240*k+3721) % 9240 = 3721 by omega]
  decide
theorem case_9240_4561 (k : Nat) : Good (9240*k+4561) := by
  apply Or.inl
  refine ⟨(1144 + 2310*k), (351197 + 1413874*k + 1422960*k*k), (36524488 + 220794266*k + 444901380*k*k + 298821600*k*k*k), ?_, ?_, ?_, ?_⟩
  · omega
  · omega
  · omega
  · grind
theorem case_9240_5401 (k : Nat) : Good (9240*k+5401) := by
  apply Or.inl
  refine ⟨(1353 + 2310*k), (1328646 + 4541460*k + 3880800*k*k), (1328646 + 4541460*k + 3880800*k*k), ?_, ?_, ?_, ?_⟩
  · omega
  · omega
  · omega
  · grind
theorem case_9240_6241 (k : Nat) : Good (9240*k+6241) := by
  apply Or.inr
  rw [show (9240*k+6241) % 9240 = 6241 by omega]
  decide
theorem case_9240_7081 (k : Nat) : Good (9240*k+7081) := by
  apply Or.inl
  refine ⟨(1773 + 2310*k), (1147122 + 2983890*k + 1940400*k*k), (225983034 + 882254310*k + 1148123900*k*k + 498036000*k*k*k), ?_, ?_, ?_, ?_⟩
  · omega
  · omega
  · omega
  · grind
theorem case_9240_7921 (k : Nat) : Good (9240*k+7921) := by
  apply Or.inr
  rw [show (9240*k+7921) % 9240 = 7921 by omega]
  decide
theorem case_9240_8761 (k : Nat) : Good (9240*k+8761) := by
  apply Or.inr
  rw [show (9240*k+8761) % 9240 = 8761 by omega]
  decide
theorem case_840_361 (k : Nat) : Good (840*k+361) := by
  by_cases h0 : k % 11 = 0
  · rw [show 840*k+361 = 9240*(k/11)+361 by omega]
    exact case_9240_361 (k/11)
  by_cases h1 : k % 11 = 1
  · rw [show 840*k+361 = 9240*(k/11)+1201 by omega]
    exact case_9240_1201 (k/11)
  by_cases h2 : k % 11 = 2
  · rw [show 840*k+361 = 9240*(k/11)+2041 by omega]
    exact case_9240_2041 (k/11)
  by_cases h3 : k % 11 = 3
  · rw [show 840*k+361 = 9240*(k/11)+2881 by omega]
    exact case_9240_2881 (k/11)
  by_cases h4 : k % 11 = 4
  · rw [show 840*k+361 = 9240*(k/11)+3721 by omega]
    exact case_9240_3721 (k/11)
  by_cases h5 : k % 11 = 5
  · rw [show 840*k+361 = 9240*(k/11)+4561 by omega]
    exact case_9240_4561 (k/11)
  by_cases h6 : k % 11 = 6
  · rw [show 840*k+361 = 9240*(k/11)+5401 by omega]
    exact case_9240_5401 (k/11)
  by_cases h7 : k % 11 = 7
  · rw [show 840*k+361 = 9240*(k/11)+6241 by omega]
    exact case_9240_6241 (k/11)
  by_cases h8 : k % 11 = 8
  · rw [show 840*k+361 = 9240*(k/11)+7081 by omega]
    exact case_9240_7081 (k/11)
  by_cases h9 : k % 11 = 9
  · rw [show 840*k+361 = 9240*(k/11)+7921 by omega]
    exact case_9240_7921 (k/11)
  rw [show 840*k+361 = 9240*(k/11)+8761 by omega]
  exact case_9240_8761 (k/11)
theorem case_840_481 (k : Nat) : Good (840*k+481) := by
  apply Or.inl
  refine ⟨(122 + 210*k), (8658 + 29550*k + 25200*k*k), (264069 + 1355820*k + 2319975*k*k + 1323000*k*k*k), ?_, ?_, ?_, ?_⟩
  · omega
  · omega
  · omega
  · grind
theorem case_840_601 (k : Nat) : Good (840*k+601) := by
  apply Or.inl
  refine ⟨(154 + 210*k), (6314 + 17234*k + 11760*k*k), (271051 + 1118671*k + 1538880*k*k + 705600*k*k*k), ?_, ?_, ?_, ?_⟩
  · omega
  · omega
  · omega
  · grind
theorem case_840_721 (k : Nat) : Good (840*k+721) := by
  apply Or.inl
  refine ⟨(182 + 210*k), (37492 + 86940*k + 50400*k*k), (37492 + 86940*k + 50400*k*k), ?_, ?_, ?_, ?_⟩
  · omega
  · omega
  · omega
  · grind
theorem case_9240_841 (k : Nat) : Good (9240*k+841) := by
  apply Or.inr
  rw [show (9240*k+841) % 9240 = 841 by omega]
  decide
theorem case_9240_1681 (k : Nat) : Good (9240*k+1681) := by
  apply Or.inr
  rw [show (9240*k+1681) % 9240 = 1681 by omega]
  decide
theorem case_9240_2521 (k : Nat) : Good (9240*k+2521) := by
  apply Or.inr
  rw [show (9240*k+2521) % 9240 = 2521 by omega]
  decide
theorem case_9240_3361 (k : Nat) : Good (9240*k+3361) := by
  apply Or.inr
  rw [show (9240*k+3361) % 9240 = 3361 by omega]
  decide
theorem case_9240_4201 (k : Nat) : Good (9240*k+4201) := by
  apply Or.inl
  refine ⟨(1053 + 2310*k), (403296 + 1769250*k + 1940400*k*k), (141556896 + 931544670*k + 2043402900*k*k + 1494108000*k*k*k), ?_, ?_, ?_, ?_⟩
  · omega
  · omega
  · omega
  · grind
theorem case_9240_5041 (k : Nat) : Good (9240*k+5041) := by
  apply Or.inr
  rw [show (9240*k+5041) % 9240 = 5041 by omega]
  decide
theorem case_9240_5881 (k : Nat) : Good (9240*k+5881) := by
  apply Or.inl
  refine ⟨(1474 + 2310*k), (582219 + 1820434*k + 1422960*k*k), (78017346 + 366204146*k + 572967780*k*k + 298821600*k*k*k), ?_, ?_, ?_, ?_⟩
  · omega
  · omega
  · omega
  · grind
theorem case_9240_6721 (k : Nat) : Good (9240*k+6721) := by
  apply Or.inl
  refine ⟨(1683 + 2310*k), (2056626 + 5650260*k + 3880800*k*k), (2056626 + 5650260*k + 3880800*k*k), ?_, ?_, ?_, ?_⟩
  · omega
  · omega
  · omega
  · grind
theorem case_9240_7561 (k : Nat) : Good (9240*k+7561) := by
  apply Or.inr
  rw [show (9240*k+7561) % 9240 = 7561 by omega]
  decide
theorem case_9240_8401 (k : Nat) : Good (9240*k+8401) := by
  apply Or.inl
  refine ⟨(2103 + 2310*k), (1612992 + 3538290*k + 1940400*k*k), (376902464 + 1240781710*k + 1361567900*k*k + 498036000*k*k*k), ?_, ?_, ?_, ?_⟩
  · omega
  · omega
  · omega
  · grind
theorem case_9240_9241 (k : Nat) : Good (9240*k+9241) := by
  apply Or.inr
  rw [show (9240*k+9241) % 9240 = 1 by omega]
  decide
theorem case_840_841 (k : Nat) : Good (840*k+841) := by
  by_cases h0 : k % 11 = 0
  · rw [show 840*k+841 = 9240*(k/11)+841 by omega]
    exact case_9240_841 (k/11)
  by_cases h1 : k % 11 = 1
  · rw [show 840*k+841 = 9240*(k/11)+1681 by omega]
    exact case_9240_1681 (k/11)
  by_cases h2 : k % 11 = 2
  · rw [show 840*k+841 = 9240*(k/11)+2521 by omega]
    exact case_9240_2521 (k/11)
  by_cases h3 : k % 11 = 3
  · rw [show 840*k+841 = 9240*(k/11)+3361 by omega]
    exact case_9240_3361 (k/11)
  by_cases h4 : k % 11 = 4
  · rw [show 840*k+841 = 9240*(k/11)+4201 by omega]
    exact case_9240_4201 (k/11)
  by_cases h5 : k % 11 = 5
  · rw [show 840*k+841 = 9240*(k/11)+5041 by omega]
    exact case_9240_5041 (k/11)
  by_cases h6 : k % 11 = 6
  · rw [show 840*k+841 = 9240*(k/11)+5881 by omega]
    exact case_9240_5881 (k/11)
  by_cases h7 : k % 11 = 7
  · rw [show 840*k+841 = 9240*(k/11)+6721 by omega]
    exact case_9240_6721 (k/11)
  by_cases h8 : k % 11 = 8
  · rw [show 840*k+841 = 9240*(k/11)+7561 by omega]
    exact case_9240_7561 (k/11)
  by_cases h9 : k % 11 = 9
  · rw [show 840*k+841 = 9240*(k/11)+8401 by omega]
    exact case_9240_8401 (k/11)
  rw [show 840*k+841 = 9240*(k/11)+9241 by omega]
  exact case_9240_9241 (k/11)
theorem case_120_121 (k : Nat) : Good (120*k+121) := by
  by_cases h0 : k % 7 = 0
  · rw [show 120*k+121 = 840*(k/7)+121 by omega]
    exact case_840_121 (k/7)
  by_cases h1 : k % 7 = 1
  · rw [show 120*k+121 = 840*(k/7)+241 by omega]
    exact case_840_241 (k/7)
  by_cases h2 : k % 7 = 2
  · rw [show 120*k+121 = 840*(k/7)+361 by omega]
    exact case_840_361 (k/7)
  by_cases h3 : k % 7 = 3
  · rw [show 120*k+121 = 840*(k/7)+481 by omega]
    exact case_840_481 (k/7)
  by_cases h4 : k % 7 = 4
  · rw [show 120*k+121 = 840*(k/7)+601 by omega]
    exact case_840_601 (k/7)
  by_cases h5 : k % 7 = 5
  · rw [show 120*k+121 = 840*(k/7)+721 by omega]
    exact case_840_721 (k/7)
  rw [show 120*k+121 = 840*(k/7)+841 by omega]
  exact case_840_841 (k/7)
theorem case_24_25 (k : Nat) : Good (24*k+25) := by
  by_cases h0 : k % 5 = 0
  · rw [show 24*k+25 = 120*(k/5)+25 by omega]
    exact case_120_25 (k/5)
  by_cases h1 : k % 5 = 1
  · rw [show 24*k+25 = 120*(k/5)+49 by omega]
    exact case_120_49 (k/5)
  by_cases h2 : k % 5 = 2
  · rw [show 24*k+25 = 120*(k/5)+73 by omega]
    exact case_120_73 (k/5)
  by_cases h3 : k % 5 = 3
  · rw [show 24*k+25 = 120*(k/5)+97 by omega]
    exact case_120_97 (k/5)
  rw [show 24*k+25 = 120*(k/5)+121 by omega]
  exact case_120_121 (k/5)
theorem case_12_13 (k : Nat) : Good (12*k+13) := by
  by_cases h0 : k % 2 = 0
  · rw [show 12*k+13 = 24*(k/2)+13 by omega]
    exact case_24_13 (k/2)
  rw [show 12*k+13 = 24*(k/2)+25 by omega]
  exact case_24_25 (k/2)
theorem case_4_5 (k : Nat) : Good (4*k+5) := by
  by_cases h0 : k % 3 = 0
  · rw [show 4*k+5 = 12*(k/3)+5 by omega]
    exact case_12_5 (k/3)
  by_cases h1 : k % 3 = 1
  · rw [show 4*k+5 = 12*(k/3)+9 by omega]
    exact case_12_9 (k/3)
  rw [show 4*k+5 = 12*(k/3)+13 by omega]
  exact case_12_13 (k/3)
theorem case_1_2 (k : Nat) : Good (1*k+2) := by
  by_cases h0 : k % 4 = 0
  · rw [show 1*k+2 = 4*(k/4)+2 by omega]
    exact case_4_2 (k/4)
  by_cases h1 : k % 4 = 1
  · rw [show 1*k+2 = 4*(k/4)+3 by omega]
    exact case_4_3 (k/4)
  by_cases h2 : k % 4 = 2
  · rw [show 1*k+2 = 4*(k/4)+4 by omega]
    exact case_4_4 (k/4)
  rw [show 1*k+2 = 4*(k/4)+5 by omega]
  exact case_4_5 (k/4)
theorem result (n : Nat) (h : 2 ≤ n) : Good n := by
  have e : 1*(n-2)+2=n := by omega
  rw [← e]
  exact case_1_2 (n-2)
#print axioms result
