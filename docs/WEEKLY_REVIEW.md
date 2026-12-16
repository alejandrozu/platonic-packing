# The weekly review (every Sunday)

_16 December 2026 (Alejandro Zarzuelo Urdiales, from JonathanGun's suggestion in
[#228](https://github.com/alejandrozu/platonic-packing/issues/228))._

A packing submission whose every candidate is certified exactly, with none rejected, is accepted at once as
**preliminary**:
- The submission workflow writes the witnesses to `records/community/` with the submitter's credit.
- It registers them in `docs/community_records.json` with `"review": {"status": "preliminary"}` and rebuilds the site,
  where they are shown marked preliminary.
- It labels the issue `preliminary` and leaves it open.

A `hold` label on an issue stops this for that issue.

**The promise on the site:** every Sunday the reviewers accept results, from the preliminary ones and from new
submissions, and they may accept results sooner during the week.

## The steps

1. **Confirm and accept:** run `python3 scripts/community_sync.py`. It labels `accepted` every open submission that the
   workflow certified as an improvement.
   - For a preliminary issue, the workflow re-checks the witness, marks its registry entry `accepted` (with
     `confirmed_on` and `confirmed_by`), removes the `preliminary` label and closes the issue.
   - For any other certified improvement, it writes the record as before.

   To accept a single issue sooner during the week, add the `accepted` label to it.
2. **Review by hand** what is not automatic: submissions with rejected, deferred or untracked candidates, other
   constructions, new categories, pull requests, and journal submissions.
3. **Integrate** the accepted results into the archive and the record tables:
   1. Run `python3 scripts/community_sync.py --no-github`. Preliminary entries are skipped until they are confirmed.
   2. Run `PP_PUBLISH_PROCS=2 python3 scripts/publish.py --no-push`, which also runs `publish_families.py`.
   3. Check that no proven value in `docs/optimality.json` is beaten.
   4. Run the tests.
   5. Open a pull request.
4. **Symmetric versions:**
   1. List the records whose packing changed: their `source.hash` differs from the base commit's.
   2. Run `python3 scripts/resymmetrize.py IDS.txt 2 > resym.jsonl`. It drops each symmetric version made from an
      earlier packing, symmetrizes the new one and keeps it only if it is VALID and CERTIFIED.
   3. Run `python3 scripts/symmetrize.py --summary`.
   4. Run `python3 scripts/symmetry_delta.py IDS.txt resym.jsonl BASE 2 > delta.json`, which gives the changes to the
      totals and the family table of `docs/SYMMETRY.md`.
   5. Run `python3 scripts/symmetry_stats.py 2 > stats.json`, which recomputes the Platonic per-problem table from scratch.
   6. Update the totals in `docs/SYMMETRY.md` and `README.md`.
5. **Close what is done**, with a thank-you to the contributors. Leave open what still needs review, with a note on why.
