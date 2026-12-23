# Status and hand-off

## Current state: 22 December 2026

The live catalogue covers **10,404 cases in 140 problems**, in dimensions 3–6. It selects 10,400 exactly certified
coordinate constructions and four source-only published values, with certified coordinate alternatives retained.
The canonical website is [polyhedrainpolyhedra.wiki](https://polyhedrainpolyhedra.wiki/).

- **Latest completed imports:** [#234](https://github.com/alejandrozu/platonic-packing/pull/234) published 2,208 changed
  record packings on 16 December; [#255](https://github.com/alejandrozu/platonic-packing/pull/255) published another
  693 on 20 December. These are changed-record counts, not counts of independent discoveries. Credit distinguishes
  constructions, refinements and deletion-derived packings. Symmetric versions were refreshed in #237 and #256.
- **Journal:** six preprints have passed initial editorial screening. Nakano's final #150 manuscript has arrived,
  and the additional Lean sources it cites were rebuilt in #244. His #232 has also passed initial screening.
  Five further manuscripts (#245, #246, #252, #253 and #254) are received and awaiting initial review. Their current
  v1.7.1 PDFs and evidence are indexed separately from the six preprints. No Journal article is recorded as accepted.
  [Journal metadata and version boundaries](docs/journal/README.md) describe the current sources and proof scopes.
- **Packing intake:** fully certified eligible batches enter as preliminary and are confirmed at the weekly review,
  or sooner by a maintainer. See [the weekly procedure](docs/WEEKLY_REVIEW.md). An empty inline form field must not
  create a rejected candidate when native witnesses are supplied in an archive. Attachment downloads retry transient
  failures with bounded attempts. The 24 tetrahedron-in-cube improvements in
  [#257](https://github.com/alejandrozu/platonic-packing/issues/257), by ctnyanya with Claude Opus 5.6, pass both trusted
  checkers and are recorded as preliminary. Their edge reductions range from 0.0290% to 4.6088%; they await the usual
  confirmation before entering the canonical archive. Their issue remains open.

Next work is the initial assessment of the five received manuscripts, independent review of the screened preprints,
and the normal exact-certification and integration procedure for new packing batches. Receipt, feasible coordinates,
global optimality and Journal acceptance have separate recorded statuses. Do not revive the November request for a
revision of #150: its final version was received on 16 December.

The dated notes below preserve the earlier search history. Their worker counts, stop state, URLs and catalogue sizes
describe those historical sessions, not the current infrastructure or an assertion that a search is running now.

## Historical state: 13 October 2026

> **State (13 Oct 2026, 08:15 Paris): the search is stopped.** The overnight bound-improvement run
> (12 Oct 16:53 – 13 Oct 08:10; cloud, laptop and 12 GitHub Actions runs) ended after Actions run 12 and was stopped
> with `state/STOP`. All 2,145 records (55 problems × n = 2…40) are certified exactly; the final publish is commit
> `ef5a2992` (08:14). The full account and analysis of this phase is **Part IV (chapters 13–19, appendix G) of
> [docs/FINAL_REPORT.md](docs/FINAL_REPORT.md)**, regenerated with `python3 scripts/report_phase2.py --assemble`.
> The custom domain polyhedrainpolyhedra.wiki is configured in `web/CNAME`.

## State on 12 Oct 2026, 22:40

> **State (12 Oct 2026, 22:40 Paris): the search is stopped and the website is live.** The project now
> covers 55 problems (Platonic, Archimedean and Catalan solids, prisms and antiprisms; n = 2…40). All 2,145 cases
> have a record, and every record is certified exactly by `certify_general.py`. The search was stopped with
> `state/STOP` after the last cases were filled (cloud workers stopped, laptop runs ended, the last GitHub Actions run
> merged; dispatch is disabled while `state/STOP` exists).
>
> * Website: **https://alejandrozu.github.io/platonic-packing/** (GitHub Pages from the `gh-pages` branch; sources in `web/`,
>   built by `scripts/site.py`, deployed by `.github/workflows/site.yml` on every push that touches `web/`,
>   `scripts/site.py` or `records/`).
> * **Pending: the custom domain polyhedrainpolyhedra.wiki** (registered at Porkbun on 12 Oct). Set its DNS to GitHub
>   Pages (Porkbun: Quick DNS Config, GitHub: A records 185.199.108-111.153, AAAA 2606:50c0:8000-8003::153, `www` CNAME
>   alejandrozu.github.io), then `echo polyhedrainpolyhedra.wiki > web/CNAME`, replace the github.io links in README.md,
>   CONTRIBUTING.md and `.github/ISSUE_TEMPLATE/`, and push; enable HTTPS in the Pages settings once the certificate
>   is issued. Everything else switches automatically (site.py and check_submission.py read `web/CNAME`).
> * Contributions: issue forms in `.github/ISSUE_TEMPLATE/`; `.github/workflows/submission.yml` runs
>   `scripts/check_submission.py` (float check + exact certificate + comparison) on every submitted packing, and on
>   the `accepted` label writes the record with the contributor's credit, rebuilds the site and closes the issue.
>   See [CONTRIBUTING.md](CONTRIBUTING.md).
> * To resume the search: `rm state/STOP` and `nohup setsid scripts/run_forever.sh > logs/supervisor.out 2>&1 &`.
>   The policy (`state/policy.json`) searches the three new families and brings every case to 10 attempts
>   (`min_attempts`).

## Earlier state (11 Oct 2026)

> **Final state (11 Oct 2026, 17:39 Paris): the search is stopped.** The workers were stopped with `state/STOP`;
> the laptop and GitHub Actions runs ended, and Actions dispatch is disabled while `state/STOP` exists. All 351
> records (nine problems × n = 2…40) are exactly certified. Everything that happened, every result and every
> lesson is in **[docs/FINAL_REPORT.md](docs/FINAL_REPORT.md)**, the complete report of the project. Its chapter 9.4
> explains how to resume and chapter 9.5 lists the places where the text below is out of date.


_Last edited 10 Oct 2026, 20:25 Paris. Live numbers: [PROGRESS.md](PROGRESS.md) and [records/README.md](records/README.md),
both regenerated automatically every 90 minutes._

## Running now

The autonomous engine (`scripts/engine.py`, started by `scripts/run_forever.sh`) searches all nine problems for
n = 2…40 indefinitely:

| id | problem | id | problem |
|---|---|---|---|
| tetintet | tetrahedra in a tetrahedron | cubincub | cubes in a cube |
| octinoct | octahedra in an octahedron | cubinoct | cubes in an octahedron |
| icoinico | icosahedra in an icosahedron | octincub | octahedra in a cube |
| dodindod | dodecahedra in a dodecahedron | dodinico | dodecahedra in an icosahedron |
| | | icoindod | icosahedra in a dodecahedron |

* 2 worker processes (the machine has 2 cores), each restarted automatically if it exits.
* **Important:** the cloud machine that runs this is suspended a few minutes after the Claude session goes idle
  (found at 13:24 on 9 Oct: the engine had stopped at 12:11). The search therefore runs only while the session is
  kept active; it resumes exactly where it stopped (all state is on disk and the best packings are in git).
  GitHub Actions would make it independent of the session (offered to Alejandro, not set up).
* A publisher every 90 minutes: records (with exact certificates) for changed cases, `records/README.md`,
  `records/SUMMARY.csv`, `PROGRESS.md`, the README results table, `site/index.html`; then `git commit` + `git push`.
* Stop: `touch state/STOP`. Resume anywhere (also after the cloud machine is reclaimed): clone the repo and run
  `nohup setsid scripts/run_forever.sh > logs/supervisor.out 2>&1 &`. The archive (`state/best/`) is in git; the pools
  of alternative packings (`state/pool/`) are not, and refill by themselves.

## What changed on 10 Oct (evening)

1. **Search settings chosen by experiment** (19:14–20:14, EXPERIMENT_LOG.md): small "gentle" hops from the current
   best gave 46.9 new bests per CPU-hour against 19–27 for the old settings, harder shaking, a bigger container
   expansion, or three candidates per attempt. `state/policy.json` now selects gentle hops, 6% fresh runs, and sends
   30% of attempts to the 41 cases with published values. `scripts/experiment.py` repeats the comparison.
2. **Published values** (docs/references.json, Erich Friedman's Packing Center): only cubes in a cube and octahedra in
   a cube have them. Tables and the viewer show a "previous" column for those two problems.
3. **Published packings as starting points** (scripts/literature.py, docs/literature/): H. Lin's and Y. Nakajima's
   packings with public coordinates. Five values are now below the published ones, all exactly certified: octahedra in
   a cube n = 21, 24, 29, 30 and cubes in a cube n = 11 (n = 11, 21 and 24 refine Lin's packings; the record files say so).
4. **Viewer**: https://alejandrozu.github.io/platonic-packing/ (gh-pages branch, refreshed by every publish via
   scripts/pages.sh): slicing, colour by orientation, piece inspection, s(n) and increment charts.

## What changed on 9 Oct (second session)

1. **Basin hopping instead of restarts** (Alejandro's idea): from a tightened packing, relax (expand, soften, shake)
   until the relative arrangement of the pieces has changed by a target amount, then re-sharpen and re-tighten. Hops
   cost 0.5–5 s vs 20–60 s for a fresh run. Plus reinsert / ascend / descend moves (README, Method §4).
2. **Monotonicity is enforced**: s(n) ≤ s(n+1) holds in the archive after every write and in the certified records;
   the test suite checks both. (The final 9 Oct 08:00 records had one violation at the 13th digit, a clearance-rounding
   artifact, 14 vs 15 tetrahedra; intermediate snapshots had real ones.)
3. **Speed**: separating-axis hints (temporal coherence) in the kernel; vectorized Newton legalization (the 20-
   dodecahedra tightening went from 120 s, unconverged, to 25 s, converged and better); both checkers ≈ 5× faster
   with a provably safe shortcut for far-apart pairs.
4. **Scope**: nine problems up to n = 40. Lattice seeds: tetrahedron of edge 4 holds 34 tetrahedra, octahedron of edge
   4 holds 44 octahedra, cube grids k³.

## Things to look at next

* Compare cubes in a cube with the literature (`docs/references.json`: Friedman's catalogue to n = 17, Nakajima's
  12-cube record) and octahedra in a cube n = 21, 24 with Hyra-results. Cases where we are above the literature
  mean the search is not converged there; cases below would be new records (to double-check carefully).
* Optimality: none of the values is proven optimal (docs/MATH.md §8 lists approaches).
* Exact touching certificates for the conjectured closed forms.
* Add the remaining 16 mixed pairs if wanted (the engine handles any pair: add it to `PROBLEMS` in scripts/engine.py).

## Known caveats

* Closed forms in the tables are conjectures from 12-digit numerics (quadratic irrationalities with small
  coefficients, matched to 1e-11); larger-coefficient matches may be coincidences.
* Tightening is local; the engine's statistics (`state/best/*/nNN.json` → `stats`) show how much effort each case got.
* `s_full` in records includes 10⁻⁷ clearance; `s_tight` is the touching limit. Five-decimal displays are truncations.
