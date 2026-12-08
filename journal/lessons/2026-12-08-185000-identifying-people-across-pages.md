# Identifying the same person across pages

Appendix items: 50, 51, 52, 53. Date: 8 December 2026 (JST).

Terms used here:

- An **identity link** (`identify` in `database/reference/appearance-decisions.json`) records that two verified `real` appearances on different pages describe the same historical person. It writes a `relationships(relationship_type='same_person')` row while keeping both appearances `review_status = 'real'` (distinct from `merge`, which collapses an extraction duplicate of one printed spot into `merged`).
- A **quick-find index (`早見表`)** is a multi-page front grid whose vertical columns trace each living branch's descent chain down to a current-residence band (`現住所`) and a chart page number.
- A **connected component** is one cluster of `real` appearances linked by `same_person` edges; counting components gives the first verified count of distinct individuals.

## Summary

Once Step 5 settled all 3,350 individual appearances, Step 6 connected every place where the same person appears on more than one page of the 1989 book across all four evidence tiers: chart `見上`/`見下` ("see above" / "see below") cross-references, the 12-page `早見表` quick-find index and p. 3 branch table, non-chart front and back matter (grave plates, preface, afterword, compilation committee), and unreferenced chart adoption double-entries. Applying **887 `identify` links** and **38 retroactive Step 5 index cleanups** reduced **2,939 verified `real` appearances** to **2,052 distinct real people** with zero new tables, zero new columns, and zero changes to the privacy register's `open` set (**264 open**).

**Item 50 (37% of `見上`/`見下` cross-references absent from extracted facts, plus printed pointer slips).** Querying `facts(fact_kind='page_reference')` found only 135 of the book's **214** chart `見上`/`見下` text runs; the remaining **79** lived only in `layout_runs`. Parsing all 214 directly from `layout_runs` joined via `passage_runs` resolved **106 chart-to-chart pairs** (plus 1 early-ancestor pair already merged in the Step 5 pilot): 102 exact reciprocal pairs and 4 non-exact pairs — one courtesy name stored as the main name, one Hanja+Hangul string tagged `ko`, one physical-book Hanja mismatch whose own Hangul gloss confirmed the match, and one physical-book pointer off by one page.

**Item 51 (global name matching on the `早見表` index would silently merge homonyms).** Because Korean genealogies reuse generation-name characters across parallel branches, matching index entries to chart entries by Hanja name alone fails silently whenever the printed index carries a Hanja variant that happens to collide with a *different* person elsewhere in the volume. Reading the `(x, y)` column geometry of `早見表` (each column's bottom chart page number at `y > 1550` and its parent/child chain) caught two direct homonym traps where an index spelling matched an unrelated chart page verbatim, plus a third where the same two-character name existed on another branch's page while the index column's father-and-son chain proved a single-character Hanja discrepancy on the column's own page. Column geometry also exposed **38 retroactive Step 5 index extraction bugs** (3 non-people — an overseas residence marker meaning "in Japan" and a split two-character branch header — plus 35 exact same-run duplicate extractions across three index pages) and 3 surviving index layout typos alongside 17 scan-verified printed-book index-vs-chart spelling variants.

**Item 52 (near-twin chart homonyms vs. proven adoptions, and front/back-matter disambiguation via `現住所`).** Across the charts, roughly 94 non-embedded Hanja names appear on two or more `real` records without a `見上`/`見下` pointer. Only **12** pairs are the same person — every one proven by explicit printed adoption notes (`系…后` / `生父…`). The remaining ~82 repeated names are distinct homonyms and must stay unlinked, including two men in different branches who share the exact same name and birth year and were born 11 days apart (verified on the scans). Conversely, two ambiguous modern figures in the front preface and back committee roster were resolved cleanly using the `現住所` (current residence) band sitting directly above the chart page number in `早見表`, letting all **26** front/back-matter named appearances link to their chart records.

**Item 53 (per-person SQLite view stall and dry-validation catching Hangul-only IDs).** Looping per person over the unindexed `dossier_entries` view stalled on 2,977 iterations; replacing the loop with one bulk join over `names`, `source_passages`, `passage_runs`, and `layout_runs` cut runtime to under half a second. Running `appearance_decisions.check()` as a dry gate before generating the HTML review page caught a mismatched `person_id` for a Hangul-only chart name (stored under a `model-*` ID rather than a `candidate-*` ID) before any review card reached the maintainer.

## Impact

- **First verified distinct-person census:** **2,939 `real` appearances** collapse cleanly into **2,052 distinct real people** via **887 `identify` links** (`775` `editor_rule` + `112` `editor`) — exact tree components with zero redundant cycles (`2,939 − 887 = 2,052`) and **1,106** total `same_person` rows including Step 5's `219` extraction merges.
- **Plausible component sizes:** `1,308` people appear once, `616` twice, `116` three times, `10` four times, `1` five times, and `1` six times (an editor who appears in the preface, index, two chart entries, afterword, and compilation committee). Only **18** index appearances legitimately stay unlinked: 17 sibling-branch founders on p. 3 (branches not charted in this volume) and 1 index entry with no corresponding chart entry.
- **Privacy register verified:** Because `publish/privacy_register.py` already treats `same_person` as a restricting peer, adding 887 `identify` links left `dated<=1920` (**264 `open`**) completely unchanged while tightening undated index, cross-reference, and front/back-matter mentions linked to post-1920 people out of `unplaceable` into `inferred-restricted` (`139 → 708`).
- **Ledger and test status:** **4,540 active decisions** (`2,327` `editor_rule`, `2,043` `assistant`, `170` `editor`; `38` superseded Step 5 index entries), `0` foreign-key errors, `0` birth-year conflicts, and all **118** database + **129** publish unit tests passing.

## How it was noticed

1. **Empirical audit before linking:** Counting `見上`/`見下` directly in `layout_runs` immediately showed 214 runs vs. 135 `facts.page_reference` rows, exposing the 79 missing facts before any matching code was written.
2. **Column-geometry matching on `早見表`:** Grouping index runs by `x` column alignment against bottom-row page numbers (`y > 1550`) separated 673 unambiguous exact matches from 70 edge cases and immediately exposed the 38 leftover index extraction bugs and 2 homonym traps.
3. **Side-by-side scan review:** Every non-exact Tier 1 pair (4), every Tier 4 adoption pair (12), every Tier 2 index/p. 3 edge case (70), every Tier 3 front/back-matter link (26), the 38 retroactive index cleanups, and a stratified 20-link random spot-check sample of the 775 auto-applied links were rendered with 180-DPI scan crops of both pages onto one consolidated HTML review page (`150` proposals + `20` spot-checks) and approved by the maintainer ("accept all").

## Root cause

- Page-level fact extraction focused on core biographical claims and left roughly one-third of printed `見上`/`見下` markers only in `layout_runs`.
- Printed genealogies contain genuine spelling variations and occasional off-by-1 page pointers between the quick-find index, the charts, and the closing committee pages — while shared generation names make exact global Hanja lookup prone to silent false merges.
- Reusing `merge` for genuine cross-page appearances would conflate extraction duplicates with real multi-page mentions and distort appearance counts.

## Fix

- **New `identify` ledger decision (`database/appearance_decisions.py`, 0 new tables, 0 new columns):** Validates both endpoints exist, neither is `dropped`, not self, no duplicate unordered pair, and refuses linking two records with conflicting verified 4-digit birth years unless `allow_date_conflict: true`; writes `relationships(relationship_type='same_person')` without changing `people.review_status`.
- **Connected-component census (`database/verify_edition.py`):** Added `check_identities()` reporting `distinct_real_people`, `same_person_links` split by `merge` vs. `identify`, and `largest_identity_component` as an automatic sanity guard against accidental mega-clusters, with unit tests in `database/test_appearance_decisions.py`.
- **Two-tier review workflow:** Exact reciprocal `見上`/`見下` pairs (`102`) and exact column-page / unique upper-ancestor `早見表` matches (`673`) auto-applied as `editor_rule`; every variant, off-by-1 pointer, adoption pair, front/back-matter link, retroactive index cleanup, and 20 spot-checks reviewed with side-by-side scan crops on one consolidated HTML page.
- **Queued follow-ups:** The 3 newly found `早見表` layout typos are logged beside Step 5's 7 typos for a later layout revision; Step 7 can now trace parent–child links across page jumps using `same_person`.

## Lesson

Keep cross-page identity links (`identify`, preserving `real` on both appearances) distinct from same-spot duplicate cleanup (`merge`, flipping the duplicate to `merged`). That keeps appearance counts accurate, requires zero schema changes, and lets connected components act as a clean sanity check on the whole book.

Read structural cross-references directly from the locked `layout_runs` rather than assuming fact extraction captured them all — and never match a Korean genealogy's quick-find index globally by name alone. Anchor every match in the index's `(x, y)` column page number, kinship chain, and `現住所` residence band, and reject any unreferenced chart homonym unless printed adoption notes or matching lineage prove it is the same person.

Dry-validate every proposed review batch against the ledger's full check function before building the review UI, and diff the privacy register after applying identity links so you can verify that `open` stays unchanged while undated post-1920 mentions tighten cleanly.

## Evidence

- The step 6 plan (`docs/plans/2026-12-08-181200-feat-step6-identify-people-plan.md`), run record (`database/runs/2026-12-08-step6-identify-people.md`), apply receipts (`apply-appearance-decisions-2026-12-08-183004.json` and `184706.json`), verification receipt (`validation-2026-12-08-step6.json`), updated typesetting/structure notes (`research/2026-12-08-typesetting-and-structure-notes.md`), and compounded learning (`docs/solutions/workflow-issues/cross-page-identity-matching-geometry-and-semantics.md`), kept in the private repository.
