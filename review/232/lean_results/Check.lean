import PackLean.NS5L.All

/-! Review of #232: each main theorem proves exactly its claim, as written in the statement files. -/

namespace PackLean.Review232

open Real PackLean.Formal PackLean.NS5L

noncomputable section

theorem review232_pr5incub_n02 :
    IsMinEdge (prism 5 1) cube 2 2 :=
  pr5incub_n02_holds

theorem review232_pr8l15incub_n02 :
    IsMinEdge (prism 8 (3 / 2)) cube 2 3 :=
  pr8l15incub_n02_holds

theorem review232_pr8l2incub_n02 :
    IsMinEdge (prism 8 2) cube 2 4 :=
  pr8l2incub_n02_holds

theorem review232_pr12l3incub_n02 :
    IsMinEdge (prism 12 3) cube 2 6 :=
  pr12l3incub_n02_holds

theorem review232_pr6l15incub_n02 :
    IsMinEdge (prism 6 (3 / 2)) cube 2 3 :=
  pr6l15incub_n02_holds

theorem review232_ap4incub_n02 :
    IsMinEdge (antiprism 4) cube 2 (2 * antiH 4) :=
  ap4incub_n02_holds

theorem review232_ap5incub_n02 :
    IsMinEdge (antiprism 5) cube 2 (2 * antiH 5) :=
  ap5incub_n02_holds

theorem review232_pr3l3incub_n02 :
    ∃ s : ℝ, 267509 / 100000 ≤ s ∧ s ≤ 267510 / 100000 ∧ p3l3Poly s = 0 ∧
    IsMinEdge (prism 3 3) cube 2 s :=
  pr3l3incub_n02_holds

theorem review232_pr3incub_n02 :
    IsMinEdge (prism 3 1) cube 2 (√6 / 2) :=
  pr3incub_n02_holds

theorem review232_pr8l3incub_n02 :
    IsMinEdge (prism 8 3) cube 2 ((4 + 3 * √2) / 2) :=
  pr8l3incub_n02_holds

theorem review232_pr6l3incub_n02 :
    IsMinEdge (prism 6 3) cube 2 ((√2 + 2 * √6) / 2) :=
  pr6l3incub_n02_holds

theorem review232_ap12incub_n02 :
    IsMinEdge (antiprism 12) cube 2 (2 * circR 12 * cos (π / 24)) :=
  ap12incub_n02_holds

theorem review232_ap6incub_n02 :
    IsMinEdge (antiprism 6) cube 2 ((√2 + √6) / 2) :=
  ap6incub_n02_holds

theorem review232_ap8incub_n02 :
    IsMinEdge (antiprism 8) cube 2 (2 * circR 8 * cos (π / 16)) :=
  ap8incub_n02_holds

theorem review232_pr6l2incub_n02 :
    IsMinEdge (prism 6 2) cube 2 ((√2 + 2 * √6) / 2) :=
  pr6l2incub_n02_holds

theorem review232_pr5l2incub_n02 :
    IsMinEdge (prism 5 2) cube 2 ((√(650 + 290 * √5) - 15 - 5 * √5) / 4) :=
  pr5l2incub_n02_holds

theorem review232_pr5l15incub_n02 :
    IsMinEdge (prism 5 (3 / 2)) cube 2 ((√(650 + 290 * √5) - 15 - 5 * √5) / 4) :=
  pr5l15incub_n02_holds

theorem review232_pr5l3incub_n02 :
    IsMinEdge (prism 5 3) cube 2 3 :=
  pr5l3incub_n02_holds

theorem review232_pr5l3incub_n03 :
    IsMinEdge (prism 5 3) cube 3 3 :=
  pr5l3incub_n03_holds

theorem review232_ap12incub_n03 :
    IsMinEdge (antiprism 12) cube 3 (2 * circR 12 * cos (π / 24)) :=
  ap12incub_n03_holds

theorem review232_ap12incub_n04 :
    IsMinEdge (antiprism 12) cube 4 (2 * circR 12 * cos (π / 24)) :=
  ap12incub_n04_holds

theorem review232_ap4incub_n02_closed :
    IsMinEdge (antiprism 4) cube 2 ((2 : ℝ) ^ (3 / 4 : ℝ)) :=
  ap4incub_n02_closed

theorem review232_ap5incub_n02_closed :
    IsMinEdge (antiprism 5) cube 2 (√(2 + 2 * √5 / 5)) :=
  ap5incub_n02_closed

end

#print axioms review232_pr5incub_n02
#print axioms review232_pr8l15incub_n02
#print axioms review232_pr8l2incub_n02
#print axioms review232_pr12l3incub_n02
#print axioms review232_pr6l15incub_n02
#print axioms review232_ap4incub_n02
#print axioms review232_ap5incub_n02
#print axioms review232_pr3l3incub_n02
#print axioms review232_pr3incub_n02
#print axioms review232_pr8l3incub_n02
#print axioms review232_pr6l3incub_n02
#print axioms review232_ap12incub_n02
#print axioms review232_ap6incub_n02
#print axioms review232_ap8incub_n02
#print axioms review232_pr6l2incub_n02
#print axioms review232_pr5l2incub_n02
#print axioms review232_pr5l15incub_n02
#print axioms review232_pr5l3incub_n02
#print axioms review232_pr5l3incub_n03
#print axioms review232_ap12incub_n03
#print axioms review232_ap12incub_n04
#print axioms review232_ap4incub_n02_closed
#print axioms review232_ap5incub_n02_closed

end PackLean.Review232
