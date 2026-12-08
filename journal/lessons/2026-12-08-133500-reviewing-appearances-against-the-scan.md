# Reviewing person appearances against the scan

Appendix items: 40, 41, 42, 43. Dates: 7–8 December 2026 (JST).

Terms used here:

- An **appearance** is one mention of a possible person in one place in the book (`people.person_id`). The database starts with 3,349 unreviewed appearances proposed by scripts and models.
- An **appearance review ledger** (`database/reference/appearance-decisions.json`) is an append-only JSON file of reviewed decisions (`appearance`, `merge`, `move_fact`, `fact_kind`, `name_span`), each recording the date (JST), the source (`editor`, `editor_rule`, or `assistant`), and the reason.
- A **shared passage** is a `source_passages` row referenced by more than one record (for example, an entry passage or a name run shared by a daughter and her husband).
- A **margin generation label** is a row header printed along the page edge, in the form `<generation>世<column>` (for example, "5th generation, first").

## Summary

Following [a model's label is not a kind](2026-12-07-195057-a-label-is-not-a-kind.md), the next stage built a ledger to classify every one of the 3,349 person records as `real`, `dropped`, or `merged`, move the 18 misplaced facts, settle the 902 index-page records, and pilot page-by-page scan review on the first ten chart and biography pages (pp. 17–26).

**Item 40 (non-people extracted as appearances).** Both deterministic scripts and vision models turned structural page elements into person records:

- On the index pages (pp. 3–16), 104 of the 902 appearances were not people: 46 generation-name patterns and headers on p. 4, 31 page numbers read as names on p. 13, 20 branch names and 6 column headings on p. 3, and the honorific marker 諱 on p. 5.
- In the same index pass, 72 `fact_kind` overrides fixed all 40 `age` facts in the entire book (every one was an index page number on p. 5) and all 30 index "births" on p. 12 (also page numbers) to `page_reference`, plus two headings to `other`.
- On pp. 17–26, five margin generation labels (row headers in the form `<generation>世<column>`) had been turned into person records and linked as ancestors' "parents", alongside two headings and one variant-name record that belonged to an existing person.

**Item 41 (duplicate extraction vs. shared daughter/husband spans).** On pp. 17–26, 8 duplicate records were merged without deleting rows (including one figure split into four records, a subject duplicated inside his own biography, and an early ancestor duplicated across facing pages). At the same time, the pilot uncovered a false-positive duplicate pattern: a daughter printed as 女 followed by her husband's name shares printed text runs with her husband's record. Those two records are distinct people sharing one span, not duplicates.

**Item 42 (truncated or absorbed names on shared passages).** Sixteen name fixes on pp. 17–26 corrected names that had absorbed adjacent date characters, split across runs, or included a wife's honorific title inside the name span. Editing a shared `source_passages` row directly would corrupt other records pointing to that passage.

**Item 43 (scope principle, unperformed spot-checks, and a surviving transcription typo).** The pilot raised a scope question about historical figures named in biographies who are not family members. The maintainer ruled that they stay `real` with the note `"named in a biography, not family"`, establishing the principle that **the database preserves every detail the book prints, not only family**. The pilot also caught a transcription typo (西 for 酉 on p. 25) that had survived whole-book proofing. Finally, although the review page included 10 spot-check cards, the maintainer accepted all other proposals in chat without opening the HTML page, so those spot-checks were not performed by the maintainer.

## Impact

- **Misplaced facts resolved and "whose" kinds retired:** All 18 misplaced facts from Lesson 25 were moved to the person they actually describe (every wife and the one daughter's husband already had a record; 11 of the 18 duplicated a date already on that record and were grouped as duplicates). The six "whose" kinds (`spouse_birth`, `spouse_death`, `spouse_burial`, `spouse_education`, `in_law_birth`, `in_law_burial`) and `spouse_rank` were retired in `book-config/fact-kinds.toml` (32 active kinds remain).
- **Privacy register impact:** Switching `publish/privacy_register.py` to read `fact_kind = 'birth'` (proven identical on all 1,628 rows before the move) and treating `same_person` as a restricting peer moved three wives born in 1822, 1840, and 1887 from `unplaceable` to `open` (264 → 267 `open` appearances on the working edition). Reclassifying the p. 12 index page numbers moved 26 index records from `date-unverified` to `unplaceable`, with no change in `open` count.
- **Wrong parent links exposed:** Discovering that margin generation labels had been linked as ancestors' "parents" exposed a class of bad parent links to clean up in the later relationship-review step.
- **Database progress:** After applying 1,271 ledger decisions, the 3,349 person records on the working edition stand at 1,041 `real`, 112 `dropped`, 8 `merged`, and 2,188 `unreviewed` (pp. 27–137 remaining).

## How it was noticed

1. **Index pages (U3, 902 records):** Grouped by page and pattern (branch table, generation-name headers, page numbers, index entries), reviewed by category, and approved by the maintainer before applying.
2. **Pilot batch (U4, pp. 17–26, 259 records):** A heuristic script flagged duplicate spans (excluding daughter/husband pairs), generation labels and numerals, absorbed date characters, titles inside names, prose mentions, and in-law records holding dates. Scan crops rendered from the cleaned spreads and layout geometry were assembled into a local HTML review page alongside database facts and links. Out of 259 records, 42 cards (16%) were flagged for the maintainer: 8 drops, 6 merges, 2 date fragments moved to wives, 16 name fixes, and 10 spot-checks.

## Root cause

- Index pages and chart margins mix structural labels, headings, and page numbers into the same visual grid as personal names, so extraction passes without page-role awareness treat them as people.
- A daughter's entry printed as 女 + husband's name genuinely overlaps the husband's name span; naive span-overlap deduplication cannot tell a duplicate record from two people sharing one printed phrase.
- Name forms point to `source_passages` that can be shared across facts and people, so fixing a name by mutating the existing passage breaks other references.
- Even after whole-book proofing, single visually similar characters (西 vs. 酉) can slip through until an appearance-level crop check reads the date in context.

## Fix

- **Schema and ledger (`database/appearance_decisions.py`, 14 tests):** Added zero new tables and one column, `people.review_status` (`unreviewed`, `real`, `dropped`, `merged`), added when the ledger is applied so existing writers using positional inserts continue to work. The ledger supports five decision types:
  - `appearance`: marks a `person_id` `real` or `dropped` with a reason.
  - `merge`: marks `person_id` `merged` and writes a `same_person` relationship to `into` with an optional `basis` (never deleting rows).
  - `move_fact`: moves a `fact_id` to an existing or newly created unnamed person and updates its `fact_kind`.
  - `fact_kind`: row-level override reapplied after text rules by `apply_fact_kinds.py` and `finalize_book.py`.
  - `name_span`: creates a new `ledger-<id>` passage from exact `passage_runs` slices, verifies that the joined printed text matches the layout (refusing any mismatch), keeps the original shared passage untouched, and records a trimmed wife honorific title as an `honour` fact when none exists (2 created in the pilot).
- **Refusal and receipts:** Unknown IDs, missing people, name spans that do not match the printed layout, or a second decision on the same item without `supersedes` abort with nothing written. Every apply writes a receipt with before/after database SHA-256 hashes, decision counts by type, and the ledger SHA-256.
- **Privacy register update (`publish/privacy_register.py`):** Reads `fact_kind = 'birth'` when present (falling back to labels on older editions) and treats `same_person` links as restricting peers. Relative labels map to `unmapped` until a ledger `move_fact` gives them their plain kind, so a relative's date left on the wrong person counts for no one.
- **Pilot heuristics updated for pp. 27–137:** Exclude daughter/husband shared spans from duplicate flags; explicitly flag margin generation labels and numerals as non-people.
- **Queued follow-ups:** The p. 25 西/酉 typo is queued for a layout correction; wrong parent links attached to dropped generation labels are deferred to the relationship-review step; cross-page identity linking (the same person printed in two places) remains a separate step.

The ledger code and tests belong to a later release stage of this repository.

## Lesson

Keep every review decision in an append-only ledger and never delete rows. A merged or dropped appearance stays in the database with its `review_status` and reason, so every change is auditable and reversible.

Handle index pages as their own class before starting chart review. Nearly one-third of the book's appearances (902 of 3,349) lived on the index pages, and reviewing them by category cleared 104 non-people and 70 misclassified page numbers in one pass.

Never mutate a shared passage to fix a name. Create a new ledger-owned passage checked against the exact printed runs, keep the original passage intact, and preserve any trimmed title as an honour fact so no printed detail is lost.

Distinguish shared text from duplicate records. When a genealogy prints a daughter as 女 + husband's name, two real people share one span; merging them would erase the daughter.

Decide early whether non-family figures in biographies belong in the database, and record when planned spot-checks were skipped. Honest provenance matters as much as clean counts.

## Evidence

- The step 5 plan and progress log (`U1`, `U2`, `U3`, and `U4` pilot entries, 7–8 December 2026 JST).
- The appearance review ledger (1,271 decisions) and apply receipts on the working edition.
- Test suites: 116 database tests and 129 publish tests passing; `verify_edition` passing; stage-2 dry leak gate passing with 0 findings.
- No model API calls were made for U1–U4; all review and ledger work ran in coding-assistant sessions.
