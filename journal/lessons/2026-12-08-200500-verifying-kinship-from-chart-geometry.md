# Verifying kinship from chart geometry instead of model guesses

Appendix items: 54, 55, 56, 57. Date: 8 December 2026 (JST).

Terms used here:

- A **chart generation band** is one horizontal row separated by scan-measured ruled lines (`database/runs/chart-row-measurements.json`). Almost every chart page (117 of 118) holds five horizontal rules dividing six consecutive generations; children in row `r` belong to the parent directly above or to the right in row `r − 1`.
- A **rejected relationship** (`reject_relationship` in `database/reference/appearance-decisions.json`) sets `relationships.review_status = 'rejected'` on a wrong model proposal without deleting the row, preserving the full audit trail.
- A **parent DAG (directed acyclic graph)** is the distinct-person parent–child network formed after merging `same_person` components; every valid lineage tree must be free of self-parenting loops and cycles.

## Summary

After Step 6 linked repeated appearances across pages, Step 7 verified every parent–child, spouse, and in-law-father relationship across the entire 1989 book. Almost half of all unverified `model_proposal` kinship rows (**713 of 1,581 = 45%**) were wrong and had to be rejected, while **1,200** genuine chart links were missing. Replacing page-scoped model guesses with scan-measured horizontal rules, right-to-left column alignment, generation-band cross-page tracking, and Step 6's `same_person` links produced **1,450 active verified `parent` links** (100% labeled: `806` `子`, `327` `女`, `317` `父`) and **617 active verified `spouse` links**, connecting **1,116 distinct descendants** in one unbroken 32-generation tree from the 1st-generation founder with **0 cycles, 0 self-loops, 0 orphans, and 0 dropped/merged endpoints**.

**Item 54 (why page-scoped vision/LLM extraction failed on 45% of kinship links).** Reading one page at a time without measured horizontal rules caused five systematic model failures:
- **Index-page dumps (377 rejections + 20 `progenitor`):** On the front quick-find index, page readers guessed hundreds of bogus `parent` links, tying dozens of unrelated descendants directly to one upper ancestor.
- **Page-top anchor dumps & inverted `child` rows (27 `child` + 29 chart overrides):** On busy chart pages, models attached grandchildren and great-grandchildren directly to the page's top-right ancestor (once emitting 27 inverted `child` links on a single page) or attached right-edge wrapped children from the *previous* page onto the new page's top-right `見上` branch head.
- **Inverted direction on wives' fathers (`父`) and biological fathers (`生父`) (31 + 1 rejections):** Models routinely reversed `person_id` and `related_person_id`, recording a wife as her father's parent (`father -> parent -> wife`) instead of `wife -> parent -> father`.
- **Missing daughters, wrapped wives, and `子`/`女` labels:** Page readers missed **279 of 321 `女` daughters**, **253 `子` sons**, **~130 `配` wife spouse links**, **~102 `父` in-law father links**, and omitted `子`/`女` markers on **975 of 977** `parent` rows.
- **Stale duplicate & non-person endpoints (135 merged + 55 dropped + 57 duplicate rows):** Model links remained attached to extraction duplicates and structural labels settled during Step 5.

**Item 55 (four physical chart-grid traps that break naive geometry rules).** Checking scan geometry across all 118 chart pages uncovered four structural quirks of the printed layout:
- **Mid-spread generation-band transition:** Normally the right-hand even page prints the spread's right-margin generation labels (`N世`) for both facing pages, but spread 17 switches mid-spread — the right-hand page stays in generations `20–25`, while the facing left-hand page prints its own margin column switching to `25–30`.
- **Long blank upper-row spans:** Prolific branches leave rows 0 and 1 empty across 6+ consecutive pages, so cross-page parent lookup must walk back through the entire active generation band rather than stopping at a fixed 5-page window.
- **Right-of-new-head wrapping:** When a page begins a fresh `見上` branch at row 0 slightly left of the right margin, children sitting to the *right* of that new head under blank row-0 whitespace belong to the previous page's leftmost father — never to the new head.
- **Wrapped `日 | 生父…` columns vs. true adoption `生父` notes:** Across the charts, 23 runs start with `生父`. Checking the immediately preceding column proved **15** end in `日` (a wife's birth date wrapping `生` onto the top of her father `父`'s column); only **8** are genuine biological-father adoption notes.

**Item 56 (role inversion on traditional `女 + husband` entries and splitting 27 single-row entries).** In traditional Korean genealogies, a daughter is recorded as `女` followed by her husband's full name and clan/office. On the 33 pre-existing pairs, the deterministic candidate row held the **husband's** name and facts (carrying a leftover `original_name_marker = '女'`) while the companion unnamed model row (`name_forms = None`) represented the **daughter** — the reverse of the 69 modern married-daughter pairs, where the candidate row is the named daughter. Splitting all **27** single-row traditional `女 + husband` entries by creating an unnamed `real` daughter (`editor-s7-d-*`, citing the `女` passage with `parent` labeled `女` to her father and `spouse` to her husband) made all 60+ traditional daughter entries uniform and cleared the 3 cases where a model had attached a parent link directly to the son-in-law.

**Item 57 (distinct-person DAG validation caught a cross-stage father–son fuse, plus privacy filter for `rejected` links).** Enforcing a distinct-person self-parenting and cycle guard inside `database/appearance_decisions.py` immediately flagged a Step 6 index mistake where a father and son on p. 16 had been merged into one component; superseding those two Step 6 decisions cleanly unfused them. Separately, a non-`子` role audit caught one remaining Step 5 cross-page continuation (a university-enrollment phrase carrying a wrapped birth fragment, moved onto the preceding page's son and dropped). Finally, because `reject_relationship` preserves wrong proposals as `review_status = 'rejected'` rather than deleting them, `publish/privacy_register.py` was updated to ignore `rejected` relationships so noisy index links cannot distort privacy classification.

## Impact

- **100% verified kinship graph (`validation-2026-12-08-step7.json`):** **1,450 active `parent` links** (`1,132` `editor_rule_reviewed` + `318` `editor_reviewed`; `806` `子`, `327` `女`, `317` `父`, `0` unreviewed, `0` unlabeled), **617 active `spouse` links** (`515` `editor_rule_reviewed` + `102` `editor_reviewed`), `1` `family_supplied` `sibling` link, and **713** wrong model proposals preserved as `rejected`.
- **Single unbroken 32-generation tree:** **1,116 distinct descendants** trace cleanly back to the 1st-generation founder across all 32 generations (`0` parent cycles, `0` self-loops, `0` active links to `dropped` or `merged` appearances). Exactly **10** descendants have two parents — all 10 are verified adoptions preserving both adoptive (`chart_geometry`) and biological (`printed_adoption`) fathers.
- **Distinct real people updated:** **2,072** (`2,052` from Step 6 + `1` unfused father/son − `1` dropped continuation − `7` biological-father mentions identified with chart records + `27` newly split unnamed daughters).
- **Privacy register & tests verified:** Working-edition `dated<=1920` stayed at **264 `open`** (unchanged; `689` `inferred-restricted`, `942` `dated>1920`, `127` `date-unverified`, `1,355` `unplaceable`, `3,377` total after refreshing `dossiers.jsonl.gz`); **119 / 119** `database` and **130 / 130** `publish` tests pass.

## How it was noticed

1. **Empirical relationship audit:** Breaking down all 1,581 non-`same_person` rows by book section, endpoint status, and marker exposed the 403 broken index links, 27 p. 30 `child` dumps, 27 inverted `父` links, 55 dropped-endpoint links, and 279 unlinked `女` daughters before any code was written.
2. **Scan-crop verification of geometry disagreements:** Comparing `chart-row-measurements.json` + right-to-left column alignment against all existing chart `parent` proposals yielded 238 agreements and only 8 disagreements; inspecting the 180-DPI scans for those 8 settled every one in minutes (including the p. 94 right-of-new-head wrap and spread 17's mid-spread generation transition).
3. **Consolidated HTML review:** Auto-applied **2,331** unambiguous `editor_rule` decisions (`1,647` verified same-page links + `684` unambiguous garbage rejections), then delivered all **459** remaining proposals (retroactive fixes, disagreements, 27 `女 + husband` splits, 6 unlinked `夫` husbands, 255 cross-page parent continuations, 68 wrapped wives, 17 wrapped in-law fathers, 14 adoption `生父` decisions) plus **20** random spot-checks on one HTML review page with side-by-side scan crops, approved by the maintainer ("accept all").

## Root cause

- Page-scoped vision/language models cannot track vertical column alignment reliably across 6-row grid charts or across page breaks without explicit scan-measured horizontal rules and page-edge carry-over state.
- Extraction schemas that leave `original_name_marker = '女'` on the husband's `candidate-*` row while creating an unnamed `model-*` daughter row make naive role rules flip husband and daughter unless checked directly against existing rows.
- Fixed-width vertical columns wrap a wife's closing birth character (`生`) onto the top of her father's column (`父…`), producing literal `生父` substrings unrelated to adoption.

## Fix

- **Ledger extension (`database/appearance_decisions.py`, 0 new tables, 0 new columns):** Added `relationship` (confirming existing or inserting `ledger-*` links with `original_label`, rule provenance `inference_rule_id`/`inference_rule_version`/`inference_evidence_ref`, and optional unnamed `new_person` + atomic `dossiers.jsonl.gz` refresh) and `reject_relationship` (setting `review_status = 'rejected'`), enforcing zero dropped/merged endpoints, zero self-parenting across `same_person` components, and zero parent cycles.
- **Privacy & edition verifiers (`publish/privacy_register.py`, `database/verify_edition.py`):** Filtered `review_status == 'rejected'` out of privacy propagation (with unit test) and added `check_kinship()` reporting active link counts, label coverage, endpoint health, self-loops, and parent cycles.
- **Deterministic chart-grid engine:** Combined scan-measured horizontal rules (`chart-row-measurements.json`), spread- and page-level margin generation numbers (`G(prev) + 1 == G(cur)`), unlimited backward search within the active generation band, preceding-column checks for wrapped `日 | 生父…`, and Step 6 `same_person` links.

## Lesson

Do not trust page-scoped LLM/vision guesses for grid-chart kinship. Measure the horizontal generation rules once from the scans, verify the margin generation numbers on **both** halves of every spread (not just the right-hand page), and let deterministic right-to-left geometry plus cross-page `same_person` links drive the family tree — reserving human crop review for cross-page continuations, disagreements, adoptions, and role splits.

Always validate the distinct-person parent graph for self-loops and cycles inside the ledger checker: a single DAG invariant catches cross-stage identity merges (like an accidental father–son merge) automatically. And whenever you reject noisy model proposals in place (`review_status = 'rejected'`) instead of deleting them, make sure every downstream consumer — starting with the privacy register — explicitly ignores rejected relationships.

## Evidence

- The step 7 plan (`docs/plans/2026-12-08-194200-feat-step7-verify-kinship-plan.md`), run record (`database/runs/2026-12-08-step7-verify-kinship.md`), apply receipts (`apply-appearance-decisions-2026-12-08-195801.json` and `200025.json`), verification receipt (`validation-2026-12-08-step7.json`), updated typesetting/structure notes (`research/2026-12-08-typesetting-and-structure-notes.md`), and compounded learning (`docs/solutions/workflow-issues/chart-grid-kinship-verification-and-layout-traps.md`), kept in the private repository.
