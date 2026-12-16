# Initial review of #232: *Two prisms or antiprisms in a cube*

**Decision (16 December 2026): the paper passes the editor's initial review.** It is published as a preprint of the
Journal for Volume 1, Issue 1 (Q4 2026). Independent peer review follows when the issue closes on 31 December 2026, as
the [preprint policy](https://polyhedrainpolyhedra.wiki/journal/policies/#preprints) says.

This report was produced by Claude (Anthropic) working for the editor, so it is an AI-assisted assessment. All the
submitted code that ran, ran on GitHub-hosted runners with a read-only token.

## 1. The submission

- **Manuscript.** *Two prisms or antiprisms in a cube: the open cases of the centre argument, and twelve more*, by
  Hirotaka Nakano (konoha-ily2), version of 14 December 2026, 32 pages: `paper/p2.pdf` of
  [packing-optimality-certificates v1.4.2](https://github.com/konoha-ily2/packing-optimality-certificates/tree/v1.4.2)
  ([doi:10.5281/zenodo.25187055](https://doi.org/10.5281/zenodo.25187055)), SHA-256 `7849f2cf…84573a4`.
- **Lean.** Release v1.4.0, commit `866435cc55ffbd5b1911cb8c1fe75e9faf2f47c3`
  ([doi:10.5281/zenodo.25184983](https://doi.org/10.5281/zenodo.25184983)). The `lean/` directory is identical in v1.4.0
  and v1.4.2.
- **Claims.** The minimal edge s\* of a cube that holds n copies of a regular prism (base edge 1) or of a uniform
  antiprism (all edges 1), in 21 cases: 18 with n = 2, and `pr5l3incub` with n = 3 and `ap12incub` with n = 3 and 4.
  Each is a Lean theorem `IsMinEdge K cube n s`. For `pr3l3incub_n02`, Lean states that the minimal edge is a root of a
  polynomial P16 in [2.67509, 2.67510], and proves separately that P16 has only one root there. Two facts are left to
  exact computation outside Lean: that P16 is irreducible, and that the value is its largest real root.

## 2. Scope, attribution and disclosures

- **Scope.** Three-dimensional convex polyhedral packing.
- **Prior work.** The submission states clearly how it relates to Papers I and II of the Journal, to the catalogue,
  to #151 and #209 (the closed forms) and to the author's first paper (#150). It claims only the 21 optimality
  results as new.
- **Disclosures.** The AI assistance is disclosed in the form, in the abstract and in Appendix E. There is no
  funding and no competing interest.
- **Rights.** The form's rights and approval boxes are ticked. The licence is MIT.

## 3. The values against the catalogue

Every claimed minimum is below the catalogue's certified record for that case, by 5 × 10⁻⁸ to 2.2 × 10⁻⁷ (relative).
This is the clearance of the stored packings, so the records are the optimal configurations up to rounding. None of the 21 records changed
in the import of 16 December (#234), and no certified packing in the catalogue is below a claimed minimum.

| case | s\* | ≈ | record `s_full` | relative gap |
|---|---|---|---|---|
| `pr5incub_n02` | 2 | 2.000000000000 | 2.0000003000003 | 1.50e-07 |
| `pr8l15incub_n02` | 3 | 3.000000000000 | 3.0000003000003 | 1.00e-07 |
| `pr8l2incub_n02` | 4 | 4.000000000000 | 4.0000003000003 | 7.50e-08 |
| `pr12l3incub_n02` | 6 | 6.000000000000 | 6.0000003000003 | 5.00e-08 |
| `pr6l15incub_n02` | 3 | 3.000000000000 | 3.0000003000003 | 1.00e-07 |
| `ap4incub_n02` | 2^(3/4) | 1.681792830507 | 1.6817931305077 | 1.78e-07 |
| `ap5incub_n02` | √(2 + 2√5/5) | 1.701301616704 | 1.7013019167044 | 1.76e-07 |
| `pr3l3incub_n02` | root of P16 | 2.675093901340 | 2.6750941934855 | 1.09e-07 |
| `pr3incub_n02` | √6/2 | 1.224744871392 | 1.2247451421026 | 2.21e-07 |
| `pr8l3incub_n02` | (4 + 3√2)/2 | 4.121320343560 | 4.1213206142705 | 6.57e-08 |
| `pr6l3incub_n02` | (√2 + 2√6)/2 | 3.156596523970 | 3.1565967946806 | 8.58e-08 |
| `ap12incub_n02` | 2R₁₂ cos(π/24) | 3.830648787770 | 3.8306489877702 | 5.22e-08 |
| `ap6incub_n02` | (√2 + √6)/2 | 1.931851652578 | 1.9318518525782 | 1.04e-07 |
| `ap8incub_n02` | 2R₈ cos(π/16) | 2.562915447742 | 2.5629156477416 | 7.80e-08 |
| `pr6l2incub_n02` | (√2 + 2√6)/2 | 3.156596523970 | 3.1565967946806 | 8.58e-08 |
| `pr5l2incub_n02` | (√(650 + 290√5) − 15 − 5√5)/4 | 2.463451651361 | 2.4634519478988 | 1.20e-07 |
| `pr5l15incub_n02` | (√(650 + 290√5) − 15 − 5√5)/4 | 2.463451651361 | 2.4634519478988 | 1.20e-07 |
| `pr5l3incub_n02` | 3 | 3.000000000000 | 3.0000002000001 | 6.67e-08 |
| `pr5l3incub_n03` | 3 | 3.000000000000 | 3.0000002000001 | 6.67e-08 |
| `ap12incub_n03` | 2R₁₂ cos(π/24) | 3.830648787770 | 3.8306489877702 | 5.22e-08 |
| `ap12incub_n04` | 2R₁₂ cos(π/24) | 3.830648787770 | 3.8306489877703 | 5.22e-08 |

R_m = 1/(2 sin(π/m)) is the circumradius of the regular m-gon with edge 1.

## 4. The polynomial P16 (`pr3l3incub_n02`)

These were checked with our own computer algebra, in exact arithmetic (sympy and FLINT):
- The polynomial `p3l3Poly` of `lean/PackLean/NS5L/SpecPr3.lean` is identical to the P16 submitted in #209.
- It is irreducible over Q.
- It has 8 real roots, and exactly one of them lies in [2.67509, 2.67510].
- That root, 2.6750939013395603092333292…, is its largest real root.

These are the two facts that the paper leaves outside Lean, and they hold. P16 also passed the catalogue's own
validator (`scripts/algebraic_values.py`) as part of #209.

## 5. The Lean build

[`review232-lean`](../../.github/workflows/review232-lean.yml), [run 49736300907](https://github.com/alejandrozu/platonic-packing/actions/runs/49736300907),
16 December 2026 ([`lean232.py`](lean232.py); summary in [`lean_results/build_summary.json`](lean_results/build_summary.json)):
- **Setup.** A fresh checkout of commit `866435cc` was used. The SHA-256 sums of the sources in
  `lean/SHA256SUMS_sources.txt` and the toolchain (`leanprover/lean4:v4.36.0-rc2`) were checked first. Mathlib came
  from its cache.
- **The build.** The import closure of `PackLean.NS5L.All` has 765 modules of the project. Each was compiled with the
  pinned `lean` binary, in 20 shards and an assembly: **765 of 765 compiled, none failed.** About 6.5 module-hours in
  all; the longest module was `NS5L.Pr5l15NearD` (23 min); the largest peak was 14.9 GB (`NS5L.Pr8l2.Seg4`).
- **Determinism.** 323 modules were compiled in more than one shard. Every copy gave the same `.olean` file.
- **Our own check file** ([`lean_results/Check.lean`](lean_results/Check.lean)) restates each of the 21 claims exactly
  as written in the statement files (`Spec*.lean`) and proves it by the case's main theorem. It does the same for the
  two closed forms `ap4incub_n02_closed` (2^(3/4)) and `ap5incub_n02_closed` (√(2 + 2√5/5)). It compiled, so each main
  theorem proves exactly its claim.
- **Axioms.** All 23 theorems of the check file depend only on `propext`, `Classical.choice` and `Quot.sound`
  ([`lean_results/Check.out`](lean_results/Check.out)). So do all 61 axiom lines that `NS5L/All.lean` prints
  ([`lean_results/All_axioms.txt`](lean_results/All_axioms.txt)).
- **Sources.** The comment-stripped sources of the 765 modules contain no `native_decide`, `sorry`, `admit`, `axiom`
  declaration or `implemented_by`.

## 6. The statements

- **Shared definitions.** The claims use the definitions of `Formal/Spec.lean`: `cube`, `Fits` (rotations and
  translations, disjoint interiors) and `IsMinEdge`. These are the definitions read for the review of #150.
- **The new pieces** (`NS5L/Spec.lean`):
  - `prism m L`: the regular m-gon of edge 1 (lateral facets at the inradius 1/(2 tan(π/m))) times [−L/2, L/2].
  - `antiprism m`: |z| ≤ h/2 and the 2m triangle facets, with h the height of the uniform antiprism of edge 1.
- **Checks of these definitions.** Two modules are in the build:
  - `NS5L/AntiVert.lean` proves that the listed vertices lie in the piece, that the edges have length 1, and that the
    convex hull of the vertices lies in the piece.
  - `NS5L/HullEq.lean` proves the converse for m ≥ 3, so each piece is exactly the convex hull of its vertices.

## 7. What was not checked

- **The manuscript.** It was read for scope, claims and attribution. Its arguments were not checked line by line;
  that is for the independent reviewers when the issue closes. The Lean theorems stand on their own, because the
  kernel checked them.
- **The author's Python** (`pp/newsolids/opt2/`, `paper/p2/make_data.py`) was not run. No Lean theorem uses it, and
  the two facts about P16 were checked independently instead (section 4).

## 8. For the final version

- Appendix D and the submission form say that a build from a fresh clone of the published version has not yet been
  made. The build of section 5 is one: the whole import closure of `PackLean.NS5L.All`, from a fresh checkout of
  v1.4.0. The author may cite it.
- As for #150, the first human review comes from the independent reviewers when the issue closes. This report is an
  AI-assisted assessment.
