# More symmetric packings in the same container

_14 November 2026. Alejandro Zarzuelo's idea; tool and runs with Claude (Anthropic)._

**The idea.** Many records have pieces that are nearly symmetric with the container. Some sit almost nested in a
corner, almost centred on a face or an edge, or almost on a mirror plane, but not exactly. Such a piece can often be
moved onto the symmetric placement without making the container any larger. The pieces near the corners and sides
should be the easiest to move; the interior ones are more constrained.

**What was done.** The container is held fixed at the record's exact size (`s_full`). The pieces are moved one at a
time, outermost first, onto symmetric placements. A move is kept only if the whole packing stays legal with the
record's clearances: every pair at least 10⁻⁷ apart and every piece at least 10⁻⁷ inside every face. Every result is
then checked like the records: `verify.py` and `certify_exact.py` for the Platonic records, `verify_general.py`
and `certify_general.py` for the prisms, Archimedean and Catalan records, and `certify_nd.py` in 4D–6D. All
10,402 records were run: 2,475 Platonic, 6,039 family and 1,888 in 4D–6D. The symmetrized packings are in [records/symmetric/](../records/symmetric/README.md), and the records
themselves are unchanged.

_Updated after the record submissions [#136](https://github.com/alejandrozu/platonic-packing/issues/136) (14 Nov)
and [#146](https://github.com/alejandrozu/platonic-packing/issues/146) (21 Nov) by Hirotaka Nakano, which improved
263 and 683 Platonic records, and the 145 packings tightened onto their contact solution in
[#151](https://github.com/alejandrozu/platonic-packing/issues/151) (28 Nov), which changed 156 records (16 Platonic, 140
in the other families), and the 88 packings by Trainjumper in
[#155](https://github.com/alejandrozu/platonic-packing/issues/155) (29 Nov), which changed 92 records with new packings,
and the 19 symmetric packings in smaller containers by Hirotaka Nakano in
[#164](https://github.com/alejandrozu/platonic-packing/issues/164) (29 Nov), which changed 29 records, and the 263
packings by Trainjumper in [#176](https://github.com/alejandrozu/platonic-packing/issues/176) and
[#177](https://github.com/alejandrozu/platonic-packing/issues/177) (1 Dec), which changed 264 records, and the 62
packings by joegun in [#190](https://github.com/alejandrozu/platonic-packing/pull/190) (4 Dec), which changed 75, and the
2,346 packings accepted on 16 Dec from #195–#231 (joegun, A. Down, nondoli11 and Hirotaka Nakano), which changed 2,208
records ([#234](https://github.com/alejandrozu/platonic-packing/pull/234)), and the 648 packings accepted on 20 Dec
from #247, #250 and #251 (Hirotaka Nakano and Stian), which changed 693 records
([#255](https://github.com/alejandrozu/platonic-packing/pull/255)), and the packings of the 66 submissions accepted on 27 Dec
from #257–#327 (joegun, Rodrigo Siboldi, whiteshade15, FlinnMen, Hirotaka Nakano and ctnyanya), which changed 1,595
records ([#328](https://github.com/alejandrozu/platonic-packing/pull/328)). The new records were symmetrized again: 54,
159, 80, 42, 14, 58, 28, 1,118, 303 and 644 of them could be made more symmetric, all certified. The older symmetric
versions of 17, 16, 12, 14, 3, 41, 14, 877, 298 and 505 others were removed, because they belong to the packings these records replace. Five
symmetric versions whose record had since been re-tightened were made again in the record's container. #164 also brought
72 more symmetric packings at the record size, found by a search constrained to a symmetry group
([below](#searching-inside-a-symmetry-group-164)); five of them were removed on 27 Dec because their records got new
packings. The numbers below are after these updates._

**In total:**
- 3,373 packings changed, all certified in their record's container.
- Pieces on symmetric placements: 63,174 → 73,659.
- The packing group grew in 98 records.

## Method ([scripts/symmetrize.py](../scripts/symmetrize.py))

**Symmetric placements.** A placement is symmetric when some symmetry of the container, other than the identity,
maps the piece onto itself. The candidate symmetry groups K are the stabilizers of the container's vertices, edge
midpoints and face centres, their rotation subgroups, single mirror planes and cyclic subgroups, largest first.

**The nearest symmetric placement.** Take a piece at (c, R) whose orientation is close to being K-symmetric (within
25°). Let φ(h) be the symmetry of the piece with R⁻¹hR ≈ φ(h). The nearest K-symmetric placement is the group average

  c* = (1/|K|) Σ h c,  R* = polar((1/|K|) Σ h R φ(h)ᵀ),

which satisfies h c* = c* and h R* = R* φ(h) exactly whenever φ is a homomorphism.

**Where the piece goes.** On an axis (a vertex, edge or face direction), the piece is first pushed as deep as it
goes: fully nested in the corner, or against the edge or the face. If that is not legal, it goes as close as possible
to where it was, within 0.35 edge lengths. On a mirror plane it is placed at the projection, or a little away from it.

**Measures.**
- A piece's *stabilizer* is the set of container symmetries that map it onto itself. Its order is 1 for a generic
  piece, 2 on a mirror plane, and for an icosahedral container 4 on an edge, 6 on a face, 10 in a corner and 120 at
  the centre.
- The *packing group* is the set of container symmetries that map the whole packing onto itself.

## Results (all 2,475 Platonic records, n = 2–100)

- 783 packings changed, 3,149 piece moves.
- Pieces on symmetric placements, over all records: 15,301 → 17,479 of 126,225.
- The packing group grew in 75 records. In 65 of them the arrangement comes from the symmetry-constrained search of #164. For example:
  - 12 dodecahedra in an icosahedron: 10 → 120 (#164)
  - 15 cubes in a cube: 2 → 48; 4 cubes in a cube: 1 → 24 (#164)
  - 15 icosahedra in a dodecahedron: 6 → 24
  - 11 octahedra in a cube and 15 octahedra in a dodecahedron: 1 → 6
  - 18 tetrahedra in a tetrahedron and 11 cubes in a cube: 1 → 3

All 783 symmetrized packings use the record's container (identical `s_full` and n). All 783 are VALID
(`verify.py`) and CERTIFIED in exact arithmetic (`certify_exact.py`). Their checker outputs sit next to each file in
[records/symmetric/](../records/symmetric/README.md).

| problem | packings changed | pieces on symmetric placements (all n) | pieces (all n) |
|---|---|---|---|
| cubes in a tetrahedron | 91 | 26 → 505 | 5,049 |
| dodecahedra in a dodecahedron | 55 | 430 → 683 | 5,049 |
| cubes in a cube | 43 | 4,125 → 4,308 | 5,049 |
| octahedra in a tetrahedron | 46 | 1,875 → 2,026 | 5,049 |
| dodecahedra in a tetrahedron | 47 | 299 → 449 | 5,049 |
| cubes in a dodecahedron | 30 | 232 → 364 | 5,049 |
| octahedra in an octahedron | 52 | 1,172 → 1,293 | 5,049 |
| icosahedra in an icosahedron | 48 | 379 → 493 | 5,049 |
| cubes in an octahedron | 52 | 665 → 777 | 5,049 |
| icosahedra in an octahedron | 44 | 1,283 → 1,354 | 5,049 |
| icosahedra in a tetrahedron | 45 | 385 → 456 | 5,049 |
| dodecahedra in an icosahedron | 32 | 270 → 339 | 5,049 |
| octahedra in a cube | 25 | 494 → 534 | 5,049 |
| tetrahedra in a tetrahedron | 31 | 832 → 870 | 5,049 |
| dodecahedra in a cube | 23 | 536 → 567 | 5,049 |
| the other 10 problems | 119 | 2,298 → 2,461 | 50,490 |

**Examples.** Coloured pieces are mapped onto themselves by the container; darker means more symmetries. The
container is the same size on both sides.

- 99 icosahedra in an icosahedron: 16 → 37 pieces on symmetric placements.
  ![](symmetry/icoinico_n99.png)
- 65 cubes in a cube: 5 → 30 (corner and face cubes aligned).
  ![](symmetry/cubincub_n65.png)
- 77 dodecahedra in a dodecahedron: 1 → 21.
  ![](symmetry/dodindod_n77.png)
- 15 icosahedra in a dodecahedron: the packing group grows from 6 to 24 (the centre piece becomes fully symmetric).
  ![](symmetry/icoindod_n15.png)
- 11 octahedra in a cube: packing group 1 → 6.
  ![](symmetry/octincub_n11.png)

## Prisms, antiprisms, Archimedean and Catalan records (6,039 records, 61 problems)

The same tool (`symmetrize.py --families`) on every family record; checked by `verify_general.py` and
`certify_general.py`, like those records.

- 2,252 packings changed, with 7,077 piece moves.
- Pieces on symmetric placements, over all records: 37,377 → 44,849 of 307,989.
- All 2,252 are VALID and CERTIFIED in the record's container.
- The packing group grew in 17 records, for example:
  - 13 triakis icosahedra in a triakis icosahedron: 1 → 6
  - 13 dodecagonal prisms of height 1.5 in a cube, 15 truncated cuboctahedra in a truncated cuboctahedron and 5 snub
    cubes in a snub cube: 1 → 4
  - 17 rhombicuboctahedra in a rhombicuboctahedron: 2 → 4

| family | records | packings changed | pieces on symmetric placements (all n) | pieces (all n) |
|---|---|---|---|---|
| prisms and antiprisms | 3,465 | 1,385 | 21,843 → 27,481 | 176,715 |
| Archimedean | 1,287 | 413 | 10,587 → 11,651 | 65,637 |
| Catalan | 1,287 | 454 | 4,947 → 5,717 | 65,637 |

**Examples.**

- 90 truncated octahedra in a truncated octahedron: 1 → 60 pieces on symmetric placements.
  ![](symmetry/tocintoc_n90.png)
- 13 triakis icosahedra in a triakis icosahedron: packing group 1 → 6.
  ![](symmetry/ktiinkti_n13.png)

## 4D–6D records (1,888 records, 54 problems)

[`scripts/symmetrize_nd.py`](../scripts/symmetrize_nd.py) does the same for the regular polytopes in 4, 5 and 6
dimensions.
- The container's symmetry group is generated by the reflections that map its vertex set to itself; every regular
  polytope has a Coxeter group, of order up to 46,080 for the 6-cube.
- The candidate subgroups are the stabilizers of vertices, edge midpoints, facet centres and the centres of facet
  intersections, plus single mirrors.
- A move is kept only if the piece keeps a 10⁻⁷ wall gap and a separating hyperplane with gap at least 10⁻⁷ to
  every neighbour.
- Moved pieces get exactly orthogonal rational rotations and fresh rational hyperplane witnesses, and `certify_nd.py`
  checks each file, as for the records.

Results:
- 338 packings changed, with 890 piece moves.
- Pieces on symmetric placements: 10,496 → 11,331 of 36,839.
- The packing group grew in 6 records:
  - 4 5-simplices in a 5-simplex: 1 → 4
  - 9 5-simplices in a 5-simplex: 1 → 3
  - 7 5-cells in a 5-cell, 16 5-cubes in a 5-orthoplex, and 5 and 8 6-cubes in a 6-orthoplex: 1 → 2
- Largest gains:
  - 24 5-cubes in a 5-simplex: 0 → 16
  - 25 24-cells in a 16-cell: 5 → 21
  - 26 tesseracts in a tesseract: 10 → 24

| dimension | records | packings changed | pieces on symmetric placements (all n) | pieces (all n) |
|---|---|---|---|---|
| 4 | 1,402 | 258 | 7,933 → 8,472 | 29,405 |
| 5 | 279 | 47 | 1,496 → 1,688 | 4,743 |
| 6 | 207 | 33 | 1,067 → 1,171 | 2,691 |

Many 4D–6D packings are lattice cuts, which are already highly symmetric. For example, 24 16-cells in a 24-cell
already have the container's full group of order 1,152, so there was less to gain than in 3D.


## What does not move: jammed packings

20 icosahedra in an icosahedron shows the limit.
- All 20 pieces are already within 0.1° of the container's orientation.
- Two pieces are only 0.03 edge lengths from being fully nested in a corner.
- Their neighbours block them: nesting either piece would need an overlap of about 0.015.

Only one piece of this record could be nested. Letting the neighbourhood relax by SLSQP at the same container size
(`pull_sym`, `pull_local` in the same script) brought one more piece within 10⁻⁶ of a symmetric placement, but not
onto it.

Most records are tight: the container is held by a rigid core of contacts, and at the record's size only the loose
pieces (rattlers and outer pieces with slack) can move. More symmetry for the jammed ones needs a new search: the
tightening constrained to a symmetry group from the start, with the record's size as the bound to beat. The linear
form of those constraints is already in `solve_sym` (centres in the fixed subspace, rotation increments in the
fixed subspace of the conjugation action).

## Searching inside a symmetry group (#164)

Hirotaka Nakano (konoha-ily2) ran that search
([#164](https://github.com/alejandrozu/platonic-packing/issues/164), 29 Nov): a sequential LP constrained to a
subgroup H of the container's group, run for every subgroup, with several seeds per orbit type, for all 25 Platonic
pairs and n = 2–100.

- **72 more symmetric packings at the record size.** Each is in the record's own container (the same `s_full`), with a
  larger packing group than the symmetric version found here. All 72 are VALID (`verify.py`) and CERTIFIED
  (`certify_exact.py`) and are now the symmetric versions in [records/symmetric/](../records/symmetric/README.md),
  credited to him. 13 have the full group of order 48 and 3 an icosahedral group of order 120. Some are far from the
  record. 20 icosahedra in an icosahedron, the jammed example above, gets a C2-symmetric arrangement (packing group
  1 → 2), 0.24 edge lengths from the record: local moves could not reach it.
- **19 smaller containers.** Symmetric arrangements that fit a smaller container than the record, by up to 4.1 %
  (70 tetrahedra in a dodecahedron, group I of order 60). They were accepted as records, and 10 more records at n − 1
  are cut from them. They are not refinements of the previous records: a local descent from the old record does not
  get close.

So for many records the most symmetric arrangement is not near the record's own. It is found by building the symmetry
in from the start.

## Reproduce

```bash
python3 scripts/symmetrize.py --all OUTDIR            # all Platonic records (about 30 minutes)
python3 scripts/symmetrize.py --families OUTDIR       # prisms, Archimedean, Catalan (about 3 hours)
python3 scripts/symmetrize_nd.py --all OUTDIR         # 4D-6D records; check with certify_nd.py
python3 scripts/symmetrize.py records/icoinico/icoinico_n96.json out.json
python3 verify.py out.json && python3 certify_exact.py out.json
python3 scripts/symmetrize.py --summary               # records/symmetric/SUMMARY.csv and README.md
python3 scripts/symmetry_figure.py RECORD.json SYMMETRIZED.json out.png
```
