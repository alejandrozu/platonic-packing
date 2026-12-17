# Lean results of the review of #150

* `<case>.out`: the axiom printouts of the review's own check of each main theorem (`PackLean/Review150/<case>.lean`,
  written by `lean150.py checkfile`). Each states `theorem review150_<case> : PackLean.Formal.<case>_n02 := <main
  theorem>`. These were compiled in the case assembly, review150-case run 46306859550 (29 Nov 2026).
* `modules.tsv`: every module compiled in the build (nine review150-lean waves and the case assembly). For each, the
  SHA-256 of its `.olean`, which is identical in every job that compiled it, then the number of jobs, the longest
  compile time, the peak memory, and the status (all `ok`).
* `Rev.out`: the revision (v1.1.0, 1 Dec 2026). The printout of `PackLean/Review150/Rev.lean`, which states
  `theorem review150_dodintet_eq : PackLean.Formal.dodintet_n02_eq := PackLean.A9q.Main.dodintet_n02_eq_proof` and
  prints the type and axioms of the new main theorems (review150-case run 46786757956, mode `rev`).
* `FinalRootP.out`, `FinalTet.out`, `FinalEqS0.out`, `FinalSound.out`: the final version (v1.3.0, 17 Dec 2026). The
  printouts of the review's check files `PackLean/Review150/Final*.lean` (written by `lean150.py checkfile`), which
  restate the claims of v1.2.0 and v1.3.0 and print the axioms of the new main theorems (review150-case run
  49981793634, mode `final`). Report, section 7.
