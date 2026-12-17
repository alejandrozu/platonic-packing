# Review of submission #150

**Manuscript.** H. Nakano, *Two Platonic solids in a Platonic container: nineteen minimal sizes, with the reduction
checked in Lean* (25 November 2026). Source: packing-optimality-certificates v1.0.0, commit `57aa64bd10`,
doi:10.5281/zenodo.24529459. Submitted in [#150](https://github.com/alejandrozu/platonic-packing/issues/150).

**Prepared by** Claude (Anthropic), working for the editor, Alejandro Zarzuelo. This review is AI-produced, like the
manuscript itself (its Section C). The decision is the editor's.

**State (29 November 2026, final).** All checks are done. **All nineteen main theorems are accepted by the Lean kernel,
and each has exactly the type of its claim in `Formal/Spec.lean`.** Each depends only on the standard axioms
`propext`, `Classical.choice` and `Quot.sound` (2.2). Everything else is in the table below and in Section 3.

**Revision (1 December 2026).** The revision (v1.1.0/v1.1.1) answers the report. Its new Lean theorems, including the
dodintet equality, build on top of this build with the standard axioms only, and all Python checks pass with the
fixed checkers. The paper is now a preprint of the Journal for Volume 1, Issue 1. Details are in Section 6.

## 1. Summary of the claims

For two copies of a Platonic solid K of edge 1 in a Platonic container C, s\*(K, C, 2) is the smallest edge of C that
holds them. The paper settles the 19 ordered pairs that were still open. With Paper II and Hosono's cubincub, this
covers all 25 pairs (checked: the 19 + 5 + 1 cases are exactly the 25 ordered pairs).

* **Theorem 2.2:** closed forms in square roots for 13 pairs. In Lean: `IsMinEdge K C 2 s`, the full statement.
* **Theorem 2.3:** for 6 pairs, s\* = s0, where s0 is the unique root of an irreducible polynomial (degree 5 to 48)
  in a rational interval.
  * In Lean: only the enclosure `EdgeBetween K C 2 a b`, with b − a ≤ 6·10⁻¹⁰.
  * The equality itself is a computer-assisted proof in Python, with exact arithmetic in the number field and ball
    arithmetic for signs.

## 2. What was checked, and how

All submitted code ran only on GitHub-hosted runners with a read-only token (workflows `review150-*`, `review/150/`).
My own checks (`review/150/independent.py`, `galois_q5.py`, `dodintet_radicals.py`) read only the submission's data
files. They do not import or run its code.

| item | how | result |
|---|---|---|
| The statement: `Formal/Spec.lean` against Definition 2.1 | read line by line: solids (vertex lists, edge 1), proper motions, `Fits`, `IsMinEdge`, `EdgeBetween`, and the 19 propositions | correct (one wording point, 3.3) |
| Sources and certificates | SHA-256 sums of all Lean sources and certificates at the commit. The 258 generated dodintet modules of the release were checked against the sums stored in git. | all agree |
| Hidden code in the Lean build | search for commands that run while Lean compiles a file (`#eval`, `run_cmd`, `initialize`, macros, elaborators, `native_decide`, `implemented_by`, …) | none outside four hand-written files. I read those four. They define the axiom audit (`#assert_std_axioms`) and proof-search tactics (`pick_l`, `vclose`, `wf_tac`, `wf2`). These only build proof terms, which the kernel then checks. The review's own axiom check uses Lean's `#print axioms`, not the project's audit. |
| Python replays | `tests/replay_all.py`: one job per case, 30 cases, on Python 3.10 with the pinned requirements | **all 30 pass** |
| The six equalities s\* = s0 | `tests/replay_all.py <case>_eq` (the one-command chains of Section 6.7, Table 6) | **all 6 pass** (tetintet 4 min, cubindod 2 min, dodindod 6 min, octinoct 11 min, icoinico 12 min, dodintet 22 min) |
| Injected-error tests | `tests/run_python_tests.py`, 21 groups (shifted targets, wrong T, corrupted multipliers, wrong κ, removed leaves, …) | **all 21 pass**: every corrupted certificate is rejected |
| The six polynomials (Table 2) | my own code: python-flint factorisation over Z, rigorous isolation of the real roots (arb), exact Sturm counts (sympy), and 100-digit roots by exact bisection | all as stated (3.1) |
| Consistency with the catalogue | none of the 19 values may exceed the best record of the catalogue, since the record is a packing | consistent for all 19 (3.4) |
| The mathematics on paper | read Sections 2 to 7 and Appendix A. Re-derived Lemma 4.1, Lemma 4.2, Lemma 4.3, T2 (the translation tetrahedron: incentre, inradius, minimum of a linear form), T3, Lemma 4.4, Corollary 4.5, the square-root-free form, the fundamental domain D_n, Lemma 5.1, Section 5.2, Lemma 6.1, Lemma 6.2 (with the paired lifting), Lemma 6.3, and the logic of Section 6.7 (scale monotonicity, the cubes ρ₁ ≥ ρ₀ + ‖p\*‖, the non-strict Lemma Q) | no error found (3.2) |
| Code behind Section 6.7 | read the acceptance test of `f6_local_cubindod.py` and the premise checks of `f6_chain_cubindod.py` | correct; one wording point (3.3) |
| **Lean build** | the pinned Lean v4.36.0-rc2 compiles every module of the 19 main theorems' import closure. Each `decide +kernel` certificate is checked by the kernel when its module compiles. Then, for each case, a file written for this review states `theorem : PackLean.Formal.<case>_n02 := <main theorem>` and prints its axioms (2.2). | **all 19 confirmed**, standard axioms only. 4,404 modules (3,557 certificate modules) were compiled in 156 runner jobs (about 241 compile hours), and none failed. 496 modules were compiled in more than one job, on different runners, and their `.olean` files are byte-identical. |

### 2.1 The far segments of D44: same statements, a proof that fits in 16 GB

The far region of each D44 case (dodindod, cubindod, icoinico, octinoct) is checked as about 9,600 segment theorems
`r_i_j : stEq (runR P sbR toks s_i i j) s_j = true`, each proved by `decide +kernel`.

**The problem.** `runR` starts with `toks.drop i`, so the kernel walks the whole token list up to step i, and the
memory grows with i:
* 3 GB near the start;
* 13.4 GB at step 45,542 for cubindod;
* about 22 GB at the end of dodindod, in agreement with the paper's Table 8.

On the 16 GB runners these swap. A dodindod segment at step 100,032 took 69 minutes per theorem, with 15 GB of
memory and 19 GB of swap, and four jobs lost contact with their runner.

**What the review did** (`review/150/lean150.py split`, `review/150/lean/SegChunk.lean`). Every segment theorem keeps
its statement word for word, and gets a different proof:
1. The lemma `runR_in2` shows that the run from step i equals the run over the one or two chunks `toksNNN` of the
   token list (the list is a concatenation of chunks of 3,000) that hold steps i to j. It is proved from the
   definitions with `List.drop_drop`, `List.drop_append_of_le_length` and `List.take_append_of_le_length`.
2. A generated module per case, `Review150.Chunks.<case>`, gives the chunks' lengths (`by decide`) and the suffixes
   `toks.drop o_c`.
3. `decide +kernel` then evaluates the segment inside those chunks only.

**Result.** The kernel checks all of it, and the axioms are `propext`, `Classical.choice` and `Quot.sound`. Measured
locally: six dodindod theorems at step 100,032 took 220 s in all, at 4.4 GB.

**What is and is not changed.** The theorems are also moved, in order, into part files named `_q<k>`. Their module
imports the parts and keeps the theorem that chains the segments. Nothing else of the submission changes. The final
check is the same: each main theorem is checked against its claim in `Formal/Spec.lean`, and its axioms are printed.

**What this means.** For these segments the review checks a proof of the same lemmas, not the submitted one. The
submitted proofs are correct exactly when the kernel can evaluate them, and they would need about 22 GB.

**Suggestion for the revision (optional).** Prove the segments through the chunks in this way. That would let anyone
check the far region on an ordinary 16 GB machine.

### 2.2 The nineteen theorems in Lean

The case assembly (`review150-case`, run 46306859550) compiled, for each case, the file
`PackLean/Review150/<case>.lean` written by `lean150.py`:

```lean
import PackLean.Formal.Spec
import <module of the main theorem>
theorem review150_<case> : PackLean.Formal.<case>_n02 := <main theorem>
#print axioms review150_<case>
#print axioms <main theorem>
```

All nineteen compile, with 1,695 modules rebuilt or loaded and none failed. Every printout reads
`depends on axioms: [propext, Classical.choice, Quot.sound]`: no `sorryAx` and no axiom of the project.

| case | main theorem | claim in Spec.lean |
|---|---|---|
| cubinoct | `Formal.Up.cubinoct_n02_proof` | `IsMinEdge cube octahedron 2 (1 + √2)` |
| icoincub, dodinico, icoinoct, icoindod, octindod, cubinico, octinico, dodincub, dodinoct | `Formal.Cases.*.<case>_n02_proof` | `IsMinEdge K C 2 s`, with the closed forms of Theorem 2.2 |
| icointet, cubintet, octintet | `Formal.Cases.*.<case>_n02_proof` | `IsMinEdge K tetrahedron 2 s` |
| tetintet, dodintet, cubindod, icoinico, dodindod, octinoct | `Formal.Cases.*.<case>_n02_proof` | `EdgeBetween K C 2 a b` (Theorem 2.3) |

The waves of the build are review150-lean runs 46201412794, 46201937254, 46246748702, 46269832561, 46297467269,
46300855548, 46302390778, 46304411642 and 46305713388. Their logs (`build_log.jsonl`, one line per module with its
`.olean` SHA-256, time and memory) are in the runs' artifacts.

## 3. Findings

### 3.1 The six algebraic values: all statements of Table 2 confirmed independently

| case | deg P | irreducible | real roots | roots in the interval | rank of s0 | s0 (40 digits) |
|---|---|---|---|---|---|---|
| tetintet | 5 | yes | 3 | 1 | largest | 1.953564244561580702920717120118231801788 |
| dodintet | 16 | yes | 16 (8 positive) | 1 | w0 = √2 s0 is the 2nd largest root of P_w | 8.477789736103879248059148361768938310797 |
| cubindod | 32 | yes | 4 | 1 | largest | 0.9155438531793994491639192187546859470477 |
| icoinico | 48 | yes | 14 | 1 | 2nd largest | 1.963086047134291036449610430903997562346 |
| dodindod | 28 | yes | 6 | 1 | 2nd largest | 1.987598085504994765106028712727488226803 |
| octinoct | 20 | yes | 8 (4 positive) | 1 | 2nd largest positive | 1.933119581160600360970996648451447091714 |

Also confirmed:

* The printed polynomials agree with the coefficient files: the quintic of Table 2, P_u, with P = P_u(s²), and P_w,
  with P(s) a constant times P_w(√2 s) P_w(−√2 s).
* The decimal expansions of Section 2.2 are correct.
* Every enclosure of `Formal/Spec.lean` contains s0, and b − a ≤ 6·10⁻¹⁰.
* The quintic factors mod 157 as 2+1+1+1, so its Galois group is S5.

### 3.2 Correctness

I found no mathematical error, and no gap between the arguments and what the code checks. Points I checked with care:

* **Lemma 4.1.** Strict separation for the open set int K′ not containing 0 is valid. −K′ = RK − t is a proper
  placement of K.
* **T2 and T3.** Re-derived:
  * Σ a_f a_fᵀ = (4/3)I gives c(R) = −(3/4) Σ h_f a_f.
  * The inradius is r(s − s₁).
  * min n·t = n·c − 3r(s − s₁)m(n).
  * 3r s₁ = (3/4) Σ h_f, so the lowest height is Φ − 3rs·m(n).
  * The square-root-free form is exactly the left side of (2), with c = s/(2√2).
* **Corollary 4.5** only needs m(±n) > 0, and m ≥ 1/3 holds.
* **Section 6.7, tetrahedral far region.** "A certificate at s_hi holds at s0" also holds for the type-M and type-S
  boxes of tetintet. The S-dependence of G̃_μ only helps: G̃_μ(s0) ≥ G̃_μ(s_hi), and Š(s0) > Š(s_hi).
* **Lemma 6.3 in its non-strict form.** This is the equality proof for icoinico, dodindod and octinoct. It is valid
  because Σ_j A_j^(k) > 0 whenever A^(k) ≥ 0, since A^(k) = −M⁻¹R(q)n₀ ≠ 0.

### 3.3 Corrections requested (minor)

1. **Reproducibility (needed).** With Python ≥ 3.10.7 or ≥ 3.11, four of the six equality chains (cubindod, icoinico,
   dodindod, octinoct) stop with `ValueError: Exceeds the limit (4300 digits) for integer string conversion`. The
   records hold integers of about 6,000 digits. Section B says "Python 3.10 or later". Please call
   `sys.set_int_max_str_digits(0)` in the checkers, or set `PYTHONINTMAXSTRDIGITS=0`, and say so. All six pass with
   the limit lifted.
2. **Section 6.7, cubindod.** "g is a lower bound of the first-order term" should say what the code bounds:
   g ≤ Σ_{i≥1} ρ^{i−1} G_i, the whole remainder (Φ − e)/ρ over the box, not only its linear part. The argument
   needs exactly this, and the code (`g_lower` in `f6_local_cubindod.py`) does it.
3. **Section 2.3.** The display "∀s ≥ 0, Fits K C n s ⇒ a ≤ s ∧ Fits K C n b" reads as if `Fits K C n b` were
   under the hypothesis. The Lean definition is (∀ s ≥ 0, Fits s → a ≤ s) ∧ Fits b, which is the intended one.
   Please add brackets.
4. **Section 9: the radicals question can now be answered.** The open problem asks which values of Theorem 2.3 can
   be expressed by radicals. The answer is: **only dodintet's**.
   * **dodintet.** P_w has a Galois group of order 16, a 2-group. Over 3,000 primes its factorisation patterns are
     4+4, 2⁴, 2²1⁴ and 1⁸, with frequencies 1/2, 5/16, 1/8 and 1/16. Over Q(√5) it splits into two quartics whose
     resolvent cubics split completely, which gives
     s0 = (√2/4)·(a + t₁√c₁ − t₂√c₂ − t₃√c₃), where
     * c₁ = 3(13 + √5)/2, c₂ = (35 + 9√5)/2 = c₁c₃/9, c₃ = 3(5 + √5)/2;
     * a = 55247105/8961058 + 11907671√5/4480529;
     * t₁ = (48351675 + 21592475√5)/17922116;
     * t₂ = 20942793/17922116 + 54619007√5/89610580;
     * t₃ = 3949581/17922116 − 1345863√5/89610580.

     Its minimal polynomial is exactly the degree-16 `s0_minpoly` of `d45_dodintet_step0.json`, and its value lies in
     [8.4777, 8.4778], so it is s0 (`review/150/dodintet_radicals.py`). So dodintet has a closed form in square
     roots, like the thirteen of Theorem 2.2.
   * **cubindod, dodindod, icoinico.** √5 lies in Q(s0) (checked exactly from the data). Over Q(√5) the minimal
     polynomial g of s0 has degree 16, 14 and 24. Factorisation patterns of g at primes above split primes give a 13-,
     11- and 17-cycle (patterns 13+2+1 above 31, 11+2+1 above 71, and 17+3+2+1+1 above 191). A transitive group with
     a prime cycle of length in (m/2, m − 3] is primitive, so by Jordan's theorem Gal(g/Q(√5)) contains A_m. These
     three values are not expressible by radicals (`review/150/galois_q5.py`).
   * **octinoct.** Gal(P_u) = S₁₀: P_u has a 10-cycle mod 59 and a 7-cycle mod 7, and its discriminant is not a
     square. So s0² is not expressible by radicals, and neither is s0. This was also reported in #151.
   * **tetintet.** S5, as stated.

   The abstract and Section 9 could say this. Optionally, dodintet could be stated with its closed form (outside
   Lean, as now).
5. **Acknowledgements.** "The values s0 proved optimal here are those of the best known configurations recorded in
   the catalogue." Strictly, the catalogue's packings are 10⁻⁸ to 7·10⁻⁸ above the proved values in twelve cases,
   because their coordinates are rounded. This includes cubindod, whose record has s_tight 0.915543919 against
   s0 = 0.9155438532. The attributions themselves match the catalogue.

### 3.4 Consistency with the catalogue

No catalogue packing beats any of the 19 values (table in `review/150/independent_results.json`).

* Every certified container s_full is above the proved value, by 6·10⁻⁸ to 3·10⁻⁷ relative.
* The touching limits s_tight are 10⁻¹⁵ to 7·10⁻⁸ above it. In three cases (cubinoct, icoinico, octinoct) the stored
  s_tight is below by less than 3.2·10⁻¹³, which is its rounding to 12 decimals.
* Every closed form conjectured in the catalogue for the 13 equals the proved value.
* The paper also proves the four n = 2 records that `docs/OPTIMALITY.md` still lists without a proof: octinoct,
  icoinico, dodindod and cubindod.

## 4. What this review does not establish

* **The six equalities rest on the Python checkers.** I ran them, read the acceptance logic of one case (cubindod)
  and the premise checks, and confirmed the polynomial facts independently. I did not re-implement the far and local
  certificate checks of the number fields. As the paper says, this part has no formal proof.
* **Lean itself is trusted:** Lean, Mathlib and the kernel. So is the match between `Formal/Spec.lean` and
  Definition 2.1, which is argued by reading (I agree with it).
* **The D44 far segments were checked through a different proof of the same lemmas** (2.1). The submitted proofs of
  those lemmas need about 22 GB to evaluate, and were not run to completion here.

## 5. Recommendation

**Accept after minor revisions** (3.3, items 1–3). The Lean build confirms the nineteen main theorems with only the
standard axioms. Items 4 and 5 of 3.3 and the chunked far-segment proofs of 2.1 are suggestions.

For the revision, as agreed with the author on #150:
* A Lean proof of the dodintet equality would be welcome. It is not a condition of acceptance, and can come in a later
  release of the certificates.
* If the revision adds Lean files, the editor builds the new modules on top of this build. If the Lean files do not
  change, nothing more needs to be built.

## 6. The revision (v1.1.0 and v1.1.1, 1 December 2026)

The author revised the paper and the certificates after this report
([#150](https://github.com/alejandrozu/platonic-packing/issues/150)). The material is release v1.1.0 of the
certificates repository (commit `54060ec691`, [doi:10.5281/zenodo.24706590](https://doi.org/10.5281/zenodo.24706590)).
v1.1.1 (commit `e3d973de2c`) differs from it only in `CITATION.cff`, `README.md` and the PDF, which is 46 pages
(the submitted one had 31).

### 6.1 What changed in the code and data

Checked with `git diff v1.0.0 v1.1.0`:
* **No `.lean` file of v1.0.0 changed.** Under `lean/`, 166 files were added. Five files were edited: `README.md`, the
  two SHA-256 lists, `build.py` and `tools/check.py`. `lean-toolchain`, `lakefile.toml` and `lake-manifest.json` are
  unchanged. So the build of section 2.2, and its nineteen theorems, still apply.
* **The certificate records are unchanged.** In `certificates/`, only the manifests and stored test results of
  octincub n = 9, dodinico n = 13 and tetintet n = 3 were regenerated, because they hold the SHA-256 of entry scripts
  that changed. The SHA-256 of every record is the same as in v1.0.0.
* **The checkers were fixed** where a broken record or run could still pass (the author's response, item 7). Our
  logs of v1.0.0 show that the two equality chains concerned reported their own pass (`chain pass/fail True`), so
  the results of section 2 do not depend on those weaknesses.

### 6.2 The new Lean files, built on top of the v1.0.0 build

The new files were built on GitHub-hosted runners with a read-only token, on top of the v1.0.0 build, with the same
pinned Lean v4.36.0-rc2 (`review150r-gen`, `review150-lean` and `review150-case` in mode `rev`).
* **The generated modules.** The 330 modules that are not stored (`A9q/GenX` 101, `BunX` 153, `LocalXK` 76) were
  written with the authors' generators (run 46730086373), after the merged E3i far trees (`coarsen.py`, 90 minutes).
  All 330 match `lean/tools/a9q/sha256_a9q.txt`. The audit for code that runs while Lean compiles finds nothing
  outside the files reviewed by hand, in the new stored files or in the generated ones.
* **The build.** The closure of the new theorems has 571 modules, 446 of them certificate modules. They were compiled
  in five waves of 47 runner jobs (runs 46748148593, 46761936119, 46764664476, 46768431880, 46772052540), and the rest
  in the assembly (run 46786757956). None failed. Every module compiled in more than one job (249 in the logs that were
  tallied) gave byte-identical `.olean` files. The largest peak memory was 13.7 GB.
* **The check file** `PackLean/Review150/Rev.lean` (written by `lean150.py`) imports the new modules and states
  `theorem review150_dodintet_eq : PackLean.Formal.dodintet_n02_eq := PackLean.A9q.Main.dodintet_n02_eq_proof`. So
  the dodintet equality has exactly the type of the claim in `Formal/SpecEq.lean`, `IsMinEdge dod tet 2 dodintet_s0`.
  * `dodintet_s0` is the expression in square roots of section 3.3, written out in `SpecEq.lean`.
  * That it is the root of the degree-16 polynomial is checked exactly outside Lean
    (`review/150/dodintet_radicals.py`: its minimal polynomial and the isolating interval).
* **Axioms.** `#print axioms` lists only `propext`, `Classical.choice` and `Quot.sound` for all ten:
  * `review150_dodintet_eq`, `dodintet_n02_eq_proof`, `BunX.All.okAll` and `LocalXDone.hlocX`;
  * the four `P1k.*.far_eq`;
  * `fitsRefl_iff_fits` and `isMinEdgeRefl_iff`.

  The printout is `review/150/lean_results/Rev.out`.
* **What the new theorems add.**
  * With the equality, `dodintet_n02` is proved in Lean in full, for its closed form.
  * `far_eq` brings into Lean the far region of the equality proofs of cubindod, icoinico, dodindod and octinoct. The
    rest of those four proofs (S̄ > C₀s₀, the local region, the upper bound) stays in Python, as the paper says.

### 6.3 Python, with the v1.1.0 checkers

Run on GitHub-hosted runners with a read-only token (`review150-replay`, run 46728278374, at commit `54060ec691`),
with Python 3.10 and the pinned packages. Python's digit limit was left at its default (4,300), so the checkers had
to lift it themselves, as the revision says they do. All 66 jobs passed:
* **All 30 replays** of `tests/replay_all.py`, including the six equality chains. The chains of tetintet and dodintet
  now end with `== all tests of this run passed: ['chain']`.
* **All 21 groups of injected-error tests** (`tests/run_python_tests.py`).
* **`tests/reject_cg4.py`:** all 8 broken inputs and runs of the checker fixes are rejected for the expected reason.
  **`tests/reject_cg7.py`:** all 9 are rejected.
* **`independent/`:** the five checks (cubindod, dodindod, octinoct, icoinico, tetintet), the two interval-form
  controls (dodindod, and octinoct, which the author had not re-run), the tetintet handover, `p1kc_run.py` (the four
  symmetric cases with the paper's R̂) and the verdict test all end with `RESULT: PASS`.
* **The side remarks:**
  * `verifier/p1_table2.py`: 0 failed, so every statement of Table 2 is confirmed by Sturm sequences.
  * `verifier/p1_galois.py`: S₅, S₁₀, and S₁₆, S₂₄, S₁₄ over Q(√5); dodintet is solvable.
  * `verifier/p1_dodintet_radical.py`: the minimal polynomial of √2 times the Ferrari form is P_w, and the form
    agrees with w0/√2 to 130 digits.

### 6.4 The revised manuscript

* **Required changes (3.3, items 1–3): all made.**
  * Every checker lifts Python's digit limit itself (Appendix B).
  * §6.7 says that g bounds the whole remainder (Φ − e)/ρ.
  * §2.3 has the brackets.
* **Attributions: made as announced.**
  * Lemma 4.1 is attributed to Paper II §2, with its Lean proofs.
  * The 13 closed forms are credited to the catalogue, ten of them from zerogap-packing.
  * Croft (1980) is cited through Firsching.
  * The question on cubintet is indeed asked in Paper II §9 (checked in its source).
* **Narrower claims.** Uniqueness of the optimal configurations is no longer claimed, and the n = 5 values are
  removed from the paper. They are still claimed in the certificates repository, from #131, so the catalogue does
  not change.
* **New material, checked:**
  * Proposition 2.6. Monotonicity in n and the four-piece configurations give n = 3, 4. The pigeonhole bound
    L ≥ 20 r_K/√6 for n = 5 is correct: the cells of the inner tetrahedron have diameter √6 L′/4.
  * Remark 2.5. It agrees with our check of section 3.3. Its odd permutations upgrade "contains the alternating group"
    to the full S₁₆, S₁₄ and S₂₄.
  * The existence argument after Lemma 4.1.
* **Small points for the final version** (no new round of review):
  1. Appendix D calls the journal's review the first human check. This review was produced by Claude (Anthropic)
     working for the editor, so it is an AI-assisted assessment. The first human review comes from the independent
     reviewers when the issue closes.
  2. §7 and §9 say only that s√ and s0 agree to 79 digits. `review/150/dodintet_radicals.py` checks exactly that the
     minimal polynomial of s√ is the degree-16 polynomial and that s√ lies in its isolating interval.
  3. Appendix B says that no full build from a fresh copy of the tag has been made. This review made one: sections
     2.2 and 6.2.
  4. Papers II and III and the cube centre lemma should be cited as preprints of the Journal (see 6.5).

### 6.5 Decision

The revision answers the report. Under the Journal's policy (the policies page, "Preprints of the Journal"), the
paper is published as a **preprint of the Journal for Volume 1, Issue 1 (Q4 2026)**. When the issue closes, the chief
editor engages independent reviewers for its preprints, and the papers they accept become the issue's articles. Until
then every paper of the Journal is a preprint, the editor's own included. The papers of the Journal are cited
accordingly, for example: "Preprint, Polyhedra in Polyhedra Journal, Volume 1, Issue 1 (Q4 2026), not yet peer
reviewed".

## 7. The final version (v1.3.1, 13 December 2026): the Lean of v1.2.0 and v1.3.0

The final manuscript (v1.3.1, [doi:10.5281/zenodo.25145022](https://doi.org/10.5281/zenodo.25145022), 50 pages)
describes Lean proofs added after the revision. They are in release v1.3.0 of the certificates repository (commit
`22e5f870ff`, [doi:10.5281/zenodo.25143176](https://doi.org/10.5281/zenodo.25143176)). This section reports their
build (17 December 2026).

### 7.1 What changed

Checked with `git diff v1.1.1 v1.3.0 -- lean`:
* **No `.lean` file of v1.1.1 changed.** 2,581 files were added. Four were edited: `README.md`,
  `SHA256SUMS_sources.txt`, `build.py` and `sources_vs_worktree.tsv`. `lean-toolchain` (v4.36.0-rc2), `lakefile.toml`
  and `lake-manifest.json` are unchanged. So the builds of sections 2.2 and 6.2 still apply.
* **The stored sources** match `SHA256SUMS_sources.txt`. The generated modules are stored, except those of A9q
  (section 6.2) and E3i (section 2.2), which were reused from those builds.
* **Code that runs while Lean compiles:** none in the build. Of the 2,555 added `.lean` files, only
  `lean/tools/a15/tab_print.lean` has an `#eval`. It is outside `PackLean` and nothing imports it. The other matches
  for `#eval` and `native_decide` are in comments.

The new main theorems:
* **v1.2.0:**
  * `A9q.RootPMain.dodintet_n02_eq_root` and `dodintet_n02_eq_unique`. The dodintet minimum is the unique root in
    [8.4777, 8.4778] of the degree-16 polynomial P of Table 2, without the closed form.
  * `A15.tetintet_n02_eq_one` and `A15.tetintet_n02_eq`: the claims of `Formal/SpecEqTet.lean`. The tetintet minimum
    is the unique root in [1.9535, 1.9536] of 576s⁵ − 2112s⁴ + 2528s³ − 1296s² + 231s + 19.
  * `Formal/SpecSound.lean`: 35 sanity theorems on the five vertex sets of `Spec.lean`. For each set they prove:
    * the number of points;
    * that distinct points are at least 1 apart;
    * that each point has exactly 3, 3, 4, 5 or 3 points at distance 1;
    * that all points lie on one sphere about the origin and sum to 0;
    * that the convex hull has nonempty interior.

    Nothing imports this file.
* **v1.3.0:** `Formal.Cases.EqS0.<case>_n02_eq_poly_proof` for cubindod, icoinico, dodindod and octinoct, the claims
  `<case>_n02_eq_poly` of `Formal/SpecEqS0.lean`. Each states that there is s in the paper's interval with
  `polyVal <case>F s = 0` and `IsMinEdge K C 2 s`, where `<case>F` is the coefficient list of the Table 2 polynomial.

### 7.2 The build, on top of the builds of v1.0.0 and v1.1.0

The new files were built on GitHub-hosted runners with a read-only token. The certificate repository was checked out
without credentials. The workflows were `review150f-base`, then `review150-lean` and `review150-case` in mode
`final`, with the pinned Lean v4.36.0-rc2 and Mathlib.
* **The closure.** The new theorems import 1,993 modules (after the split of section 2.1). Of those, 851 had been
  compiled in the earlier builds and were reused (run 49909850821), and 580 certificate modules were new.
* **The waves.** The 580 were compiled in five waves (runs 49910949634, 49938585494, 49951597112, 49965734030 and
  49976746214). The rest were compiled in the assembly (run 49981793634). No module failed.
  * In the first wave, one runner was lost after 52 minutes, and so was its retry. This is the sign of a machine
    starved of memory. Its modules were built again in a cgroup with a 14 GB ceiling, and every module then compiled.
  * The jobs compiled 1,101 modules in about 25 compile hours, with a peak memory of 14.3 GB.
  * 521 modules were compiled in more than one job, and each gave byte-identical `.olean` files.
* **The split of section 2.1, again.** Fourteen far modules of icoinico that the earlier builds had not needed are in
  the closure: `D44.Icoinico.KR.Far01`, `Far03`, `Far42`–`Far44`, `Far46`–`Far51`, `Far58`, `Far59` and `Far63`. Their
  segment theorems kept their statements and were proved through the chunks, as in section 2.1.

### 7.3 The check files and the axioms

`lean150.py` wrote four check files, each loading only what its theorems need (`PackLean/Review150/Final*.lean`).
* **`FinalRootP`** states, with P written out coefficient by coefficient:
  * `review150_dodintet_root`: for s in [84777/10000, 84778/10000] with P(s) = 0, `IsMinEdge dod tet 2 s`;
  * `review150_dodintet_unique`: the ∃! form.

  It proves them by the authors' theorems. P is the polynomial of Table 2, checked in section 3.1: irreducible, with
  one root in the interval, s0 = 8.47778973610….
* **`FinalTet`** proves `tetintetP = fun s => 576 * s ^ 5 − … + 19` by `rfl`, with the coefficients taken from the
  catalogue's polynomial of `tetintet_n02` (`docs/algebraic_values.json`). It then states the claims
  `tetintet_n02_eq_one`, `tetintet_n02_eq_root` and `tetintet_n02_eq_unique` and proves them by the authors' theorems.
* **`FinalEqS0`** proves that each of `cubindodF`, `icoinicoF`, `dodindodF` and `octinoctF` equals the catalogue's
  coefficient list for that record, by `rfl`. It then states the four claims `<case>_n02_eq_poly` and proves them by
  the authors' theorems. So the polynomials in the Lean claims are those of Table 2 and of the catalogue.
* **`FinalSound`** prints the type and axioms of the 35 theorems of `SpecSound.lean`.

All four compile. `#print axioms` lists only `propext`, `Classical.choice` and `Quot.sound` for every one of the 55
theorems printed:
* the two restated dodintet theorems and the authors' two;
* the two tetintet claims and the authors' two;
* the four claims of `SpecEqS0` and the authors' four;
* the 35 of `SpecSound`.

The printouts are in `review/150/lean_results/` (`Final*.out`).

### 7.4 What this adds

* **All 19 minima of the paper are now proved in Lean,** each as `IsMinEdge K C 2 s`:
  * 13 for closed forms (section 2);
  * dodintet for its closed form (section 6.2) and as the root of P (7.3);
  * the other five as the root of their Table 2 polynomial in a rational interval.

  For those five, the Python of the equality chains is no longer needed. The far regions came in v1.1.0, and the
  rest of the proof (S̄ > C₀s₀, the local region, the upper bound) now comes in v1.3.0.
* **Trusted, not checked:** Lean, Mathlib and the kernel, and that the claim files (`Spec.lean`, `SpecEq.lean`,
  `SpecEqTet.lean`, `SpecEqS0.lean`) state the paper's problem. The new claim files were read for this section. They
  use only `IsMinEdge` and the solids of `Spec.lean`, and a root of an explicit polynomial in a rational interval.
