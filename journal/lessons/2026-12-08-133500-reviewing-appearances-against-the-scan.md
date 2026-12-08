# Reviewing person appearances against the scan

Appendix items: 40, 41, 42, 43, 44, 45, 46. Dates: 7–8 December 2026 (JST).

Terms used here:

- An **appearance** is one mention of a possible person in one place in the book (`people.person_id`). The database starts with 3,349 unreviewed appearances proposed by scripts and models.
- An **appearance review ledger** (`database/reference/appearance-decisions.json`) is an append-only JSON file of reviewed decisions (`appearance`, `merge`, `move_fact`, `fact_kind`, `name_span`), each recording the date (JST), the source (`editor`, `editor_rule`, or `assistant`), and the reason.
- A **shared passage** is a `source_passages` row referenced by more than one record (for example, an entry passage or a name run shared by a daughter and her husband).
- A **margin generation label** is a row header printed along the page edge, in the form `<generation>世<column>` (for example, "5th generation, first").

## Summary

Following [a model's label is not a kind](2026-12-07-195057-a-label-is-not-a-kind.md), the next stage built a ledger to classify every one of the 3,349 person records as `real`, `dropped`, or `merged`, move the 18 misplaced facts, settle the 902 index-page records, pilot page-by-page scan review on pp. 17–26, and run the first 20-page batch on pp. 27–46 (bringing the database past the halfway mark: 1,650 of 3,349 records reviewed).

**Item 40 (non-people extracted as appearances).** Both deterministic scripts and vision models turned structural page elements into person records:

- On the index pages (pp. 3–16), 104 of the 902 appearances were not people: 46 generation-name patterns and headers on p. 4, 31 page numbers read as names on p. 13, 20 branch names and 6 column headings on p. 3, and the honorific marker 諱 on p. 5.
- In the same index pass, 72 `fact_kind` overrides fixed all 40 `age` facts in the entire book (every one was an index page number on p. 5) and all 30 index "births" on p. 12 (also page numbers) to `page_reference`, plus two headings to `other`.
- On pp. 17–26, five margin generation labels (row headers in the form `<generation>世<column>`) had been turned into person records and linked as ancestors' "parents", alongside two headings and one variant-name record that belonged to an existing person.
- On pp. 27–46, two more non-people were dropped: a single cyclical-year character (`辰` from `丙辰生`, wrapped onto a new column) turned into an unnamed person, and a cross-reference (`見下`, "see below").

**Item 41 (duplicate extraction vs. shared daughter/husband spans).** On pp. 17–26, 8 duplicate records were merged without deleting rows (including one figure split into four records, a subject duplicated inside his own biography, and an early ancestor duplicated across facing pages). On pp. 27–46, 17 duplicate chart-subject records on a single page (across 10 men) plus four other same-person duplicates (an alternate-name mention, a duplicate father-in-law, a Hangul reading turned into a man's "parent", and a daughter's `女` marker split from her Hangul given name into a fake spouse pair) were merged. At the same time, the pilot uncovered a false-positive duplicate pattern: a daughter printed as `女` followed by her husband's name shares printed text runs with her husband's record. Those two records are distinct people sharing one span, not duplicates.

**Item 42 (truncated or absorbed names on shared passages).** Sixteen name fixes on pp. 17–26 and 67 on pp. 27–46 corrected names that had absorbed adjacent date characters, split across runs, or included a wife's honorific title inside the name span. Editing a shared `source_passages` row directly would corrupt other records pointing to that passage.

**Item 43 (scope principle, unperformed spot-checks, and surviving transcription typos).** The pilot raised a scope question about historical figures named in biographies who are not family members. The maintainer ruled that they stay `real` with the note `"named in a biography, not family"`, establishing the principle that **the database preserves every detail the book prints, not only family**. Crop-level review also caught two transcription typos that had survived whole-book proofing: `西` for `酉` on a p. 25 date, and a vowel misreading on a p. 34 Hangul name gloss (`희증` printed in the scan). Finally, although both the pilot and batch 2 review pages included 10 random spot-check cards each, the maintainer accepted the proposals in chat without opening the spot-checks, so those 20 spot-checks were not independently inspected by the maintainer.

**Item 44 (cross-page `unnamed` continuations and fake wife-surname `parent` records).** On pp. 27–46, entries wrapping across page breaks or column boundaries produced 12 `unnamed` placeholder records — including three separate `unnamed` husband records created on p. 28 for one man's three wives continuing from the left edge of p. 27. On p. 30, four fake `parent` records were sliced out of the final two characters (`<surname>氏`) of four wives' titled names (`配貞夫人[clan][surname]氏`), two of which also carried the wives' own death and burial facts.

**Item 45 (typesetter omission of `父`, non-adjacent/numeral absorbed date characters, and a fourth wife title).**

- On p. 27, an 1819 wife entry prints `配 [clan seat] [surname]氏 [father's given name] 己卯` with no `父` marker before her father's name. Full-resolution crop inspection showed **no blank gap and no faded ink**: the column sits at the exact standard 9-character `配` pitch (`配` raised one slot + 8 evenly spaced characters), proving a typesetter omission in the 1989 book rather than scan loss. Historical convention settled the ambiguity: 19th-century wives are never printed with given names in this volume, and 20th-century wives who *do* have given names drop `氏` entirely rather than printing `氏` + given name.
- The pilot's stem-ending heuristic missed 12 absorbed date characters on pp. 27–46 because the continuation column was not at `run_index + 1` or began with a numeral (`一` from an 1887 year) rather than a heavenly stem (`甲…癸`). It also missed a fourth wife honorific title (`恭人`, alongside `貞敬夫人`, `貞夫人`, and `淑夫人`).

**Item 46 (ledger re-apply idempotency bug on `name_span` with `from_text`, and privacy-register false-open fathers).**

- Running the ledger apply script a second time after the pilot revealed a bug in `database/appearance_decisions.py`: `name_span` checked `from_text` against current `name_forms.text`, which succeeded on a fresh database but would reject an already-applied `name_span` on re-apply (because `name_forms.text` already held the fixed text).
- When a missing wife record on p. 30 had no separate `people` row, creating a bare `editor-*` record without a `names` row would fail `verify_edition.py`'s dossier check (`all(d['entries'] and d['names'])`). Because a duplicate gap-review record on the same run already held the wife's facts and a valid `names` row, respanning that record to the wife's clan name and moving the two father facts to the father's record gave both real people clean dossiers without breaking verification.

## Impact

- **Misplaced facts resolved and "whose" kinds retired:** All 18 misplaced facts from Lesson 25 (U2) plus 18 more in batch 2 (pp. 27–46, mostly wife birth/death/burial facts attached to in-law father records) were moved to the person they actually describe. The six "whose" kinds (`spouse_birth`, `spouse_death`, `spouse_burial`, `spouse_education`, `in_law_birth`, `in_law_burial`) and `spouse_rank` were retired in `book-config/fact-kinds.toml` (32 active kinds remain).
- **Privacy register impact:**
  - After U2, switching `publish/privacy_register.py` to read `fact_kind = 'birth'` (proven identical on all 1,628 rows before the move) and treating `same_person` as a restricting peer moved three wives born in 1822, 1840, and 1887 from `unplaceable` to `open` (**264 → 267** `open`).
  - After U3, reclassifying the p. 12 index page numbers moved 26 index records from `date-unverified` to `unplaceable` (still **267** `open`).
  - After batch 2 (pp. 27–46), moving wife births off in-law father records moved `open` from **267 → 266**: one father-in-law moved from falsely `open` (dated by his daughter's 1912 birth, which was already on her own record) back to `unplaceable` (`-1`), while two 19th-century wives swapped `open` status off their fathers (net `0`).
- **Wrong links exposed for Step 7:** Margin generation labels linked as ancestors' "parents" (p. 18), a Hangul reading linked as its own subject's "parent" (p. 34), and a repurposed wife record needing a spouse link (p. 30) are queued for relationship review.
- **Database progress (as of 8 December 2026 JST):** 1,845 active ledger decisions applied (`1,605` appearance, `45` merge, `39` move_fact, `72` fact_kind, `84` name_span; by source: `11` editor, `1,169` editor_rule, `665` assistant). The 3,349 person records on the working edition stand at **1,491 `real`, 114 `dropped`, 45 `merged`, and 1,699 `unreviewed`** (pp. 47–137 remaining).

## How it was noticed

1. **Index pages (U3, 902 records):** Grouped by page and pattern (branch table, generation-name headers, page numbers, index entries), reviewed by category, and approved by the maintainer before applying.
2. **Pilot batch (U4, pp. 17–26, 259 records):** A heuristic script flagged duplicate spans (excluding daughter/husband pairs), generation labels and numerals, absorbed date characters, titles inside names, prose mentions, and in-law records holding dates. Scan crops rendered from the cleaned spreads at 180 DPI (2520×1800, matching the layout coordinate space) were assembled into a local HTML review page: 42 cards (16%) flagged for the maintainer.
3. **Batch 2 (U4, pp. 27–46, 489 records):** Switched to 20-page batches with routine name fixes (absorbed date characters and wife titles) listed in a summary table rather than individual cards, and 17 same-page chart-subject duplicates grouped in one summary card. 42 cards + 17 grouped duplicates + 63 routine fixes went to the maintainer, along with one open question on the p. 27 omitted `父`.

## Root cause

- Index pages and chart margins mix structural labels, headings, and page numbers into the same visual grid as personal names, so extraction passes without page-role awareness treat them as people.
- Page-scoped extraction cannot see the previous page's left edge, so chart entries that wrap across page or column breaks spawn `unnamed` placeholder people.
- A daughter's entry printed as `女` + husband's name genuinely overlaps the husband's name span; naive span-overlap deduplication cannot tell a duplicate record from two people sharing one printed phrase. Conversely, a modern daughter printed as `女` + Hangul given name looks structurally similar to `女` + husband's name to a model reader.
- Name forms point to `source_passages` that can be shared across facts and people, so fixing a name by mutating the existing passage breaks other references.
- Fixed 9-character `配` columns frequently place the first character of a wife's date (either a heavenly stem or a numeral `一`) immediately after her father's two-character name, and an extraction regex that reads 3 characters swallows it.
- Even after whole-book proofing, single visually similar characters (`西` vs. `酉`, or one Hangul vowel) and printer omissions in the source book (`父` dropped in 1989 typesetting) surface only when each person's crop is checked in context.

## Fix

- **Schema and ledger (`database/appearance_decisions.py`, 14 tests):** Added zero new tables and one column, `people.review_status` (`unreviewed`, `real`, `dropped`, `merged`), added when the ledger is applied so existing writers using positional inserts continue to work. Supports five decision types: `appearance`, `merge` (with optional `basis`, never deleting rows), `move_fact`, `fact_kind`, and `name_span` (creates a new `ledger-<id>` passage verified against `layout_runs`, leaves the original shared passage intact, and records a trimmed wife title as an `honour` fact when none exists — 19 created across pilot + batch 2).
- **Idempotency fix:** Updated `name_span` validation in `database/appearance_decisions.py` to accept an already-applied `name_span` (`names.source_passage_id == 'ledger-' + id` and `text` present in `name_forms`) even when `from_text` is specified, and added a regression assertion in `database/test_appearance_decisions.py`.
- **Refusal and receipts:** Unknown IDs, missing people, name spans that do not match the printed layout, or a second decision on the same item without `supersedes` abort with nothing written. Every apply writes a receipt with before/after database SHA-256 hashes, decision counts by type and source, and the ledger SHA-256.
- **Privacy register update (`publish/privacy_register.py`):** Reads `fact_kind = 'birth'` when present (falling back to labels on older editions) and treats `same_person` links as restricting peers. Relative labels map to `unmapped` until a ledger `move_fact` gives them their plain kind.
- **Heuristics tightened for later batches (pp. 47–137):** Exclude daughter/husband shared spans from duplicate flags; flag margin generation labels and numerals; check all 3-character father-in-law names ending in a heavenly stem *or* numeral regardless of `run_index` adjacency; include `恭人` alongside `*夫人` titles; match `pdftoppm` rendering DPI (180 DPI → 2520×1800) to the layout coordinate space before drawing crop boxes.
- **Queued follow-ups:** The p. 25 `西`/`酉` and p. 34 Hangul vowel typos are queued for layout corrections; wrong/missing links exposed during appearance review are deferred to Step 7; cross-page identity linking (the same person printed in two places) remains Step 6.

The ledger code and tests belong to a later release stage of this repository.

## Lesson

Keep every review decision in an append-only ledger and never delete rows. A merged or dropped appearance stays in the database with its `review_status` and reason, so every change is auditable and reversible — and test idempotent re-application with every optional validation field (`from_text`, `title`) enabled.

Handle index pages as their own class before starting chart review. Nearly one-third of the book's appearances (902 of 3,349) lived on the index pages, and reviewing them by category cleared 104 non-people and 70 misclassified page numbers in one pass.

Never mutate a shared passage to fix a name. Create a new ledger-owned passage checked against the exact printed runs, keep the original passage intact, and preserve any trimmed title as an honour fact so no printed detail is lost.

Check `unnamed` records against the left edge of the previous page before treating them as missing people. In vertical right-to-left charts, wrapped entries routinely land at the top-right edge of the next page and spawn duplicate `unnamed` placeholders.

Use both scan geometry and historical convention to distinguish scan loss from a source-book typesetter omission. Even spacing at the standard column pitch rules out faded ink, and period naming rules (whether wives carry given names, and whether `氏` is dropped when they do) settle what the printed line means.

Audit the privacy register after every review batch, not just at the end. Moving wife births off father-in-law records both opened wives who belonged open and closed a father-in-law who had been falsely opened by his daughter's birth date.

Decide early whether non-family figures in biographies belong in the database, and record honestly when planned spot-checks were skipped.

## Evidence

- The step 5 plan and progress log (`U1`, `U2`, `U3`, `U4` pilot, and `U4` batch 2 entries, 7–8 December 2026 JST).
- The step 5 technical run record (`database/runs/2026-12-08-step5-appearance-review.md`) and typesetting/structure research note (`research/2026-12-08-typesetting-and-structure-notes.md`), kept in the private repository.
- The appearance review ledger (1,845 active decisions) and apply receipts on the working edition.
- Test suites: 116 database tests and 129 publish tests passing; `verify_edition` passing; stage-2 dry leak gate passing with 0 findings.
- No model API calls were made for U1–U4 batch 2; all review and ledger work ran in coding-assistant sessions.
