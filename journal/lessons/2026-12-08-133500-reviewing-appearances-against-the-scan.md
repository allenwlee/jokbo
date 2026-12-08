# Reviewing person appearances against the scan

Appendix items: 40, 41, 42, 43, 44, 45, 46, 47, 48, 49. Dates: 7–8 December 2026 (JST).

Terms used here:

- An **appearance** is one mention of a possible person in one place in the book (`people.person_id`). The database starts with 3,349 unreviewed appearances proposed by scripts and models.
- An **appearance review ledger** (`database/reference/appearance-decisions.json`) is an append-only JSON file of reviewed decisions (`appearance`, `merge`, `move_fact`, `fact_kind`, `name_span`), each recording the date (JST), the source (`editor`, `editor_rule`, or `assistant`), and the reason.
- A **shared passage** is a `source_passages` row referenced by more than one record (for example, an entry passage or a name run shared by a daughter and her husband).
- A **margin generation label** is a row header printed along the page edge, in the form `<generation>世<column>` (for example, "5th generation, first").

## Summary

Following [a model's label is not a kind](2026-12-07-195057-a-label-is-not-a-kind.md), the next stage built a ledger to classify every one of the 3,349 person records as `real`, `dropped`, or `merged`, move the 18 misplaced facts, settle the 902 index-page records, pilot page-by-page scan review on pp. 17–26, and complete all six remaining batches across pp. 27–137, the pp. 1–2 preface, and the unnumbered front plates — settling all **3,350** appearances (3,349 original + 1 missing wife record created during closeout) with **0 `unreviewed`** remaining.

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

- On p. 27, an 1819 wife entry prints `配 [clan seat] [surname]氏 [father's given name] 己卯` with no `父` marker before her father's name. Full-resolution crop inspection showed **no blank gap and no faded ink**: the column sits at the exact standard 9-character `配` pitch (`配` raised one slot + 8 evenly spaced characters), proving a typesetter omission in the 1989 book rather than scan loss. Historical and branch-section conventions settled the ambiguity: 19th-century wives are never printed with given names in this volume, and in the book's earlier branches (pp. 17–68) modern wives with printed given names drop `氏` entirely (though see Item 48 for later branches starting at p. 69).
- The pilot's stem-ending heuristic missed 12 absorbed date characters on pp. 27–46 because the continuation column was not at `run_index + 1` or began with a numeral (`一` from an 1887 year) rather than a heavenly stem (`甲…癸`). It also missed a fourth wife honorific title (`恭人`, alongside `貞敬夫人`, `貞夫人`, and `淑夫人`).

**Item 46 (ledger re-apply idempotency bug on `name_span` with `from_text`, and privacy-register false-open fathers).**

- Running the ledger apply script a second time after the pilot revealed a bug in `database/appearance_decisions.py`: `name_span` checked `from_text` against current `name_forms.text`, which succeeded on a fresh database but would reject an already-applied `name_span` on re-apply (because `name_forms.text` already held the fixed text).
- When a missing wife record on p. 30 had no separate `people` row, creating a bare `editor-*` record without a `names` row would fail `verify_edition.py`'s dossier check (`all(d['entries'] and d['names'])`). Because a duplicate gap-review record on the same run already held the wife's facts and a valid `names` row, respanning that record to the wife's clan name and moving the two father facts to the father's record gave both real people clean dossiers without breaking verification. When a second missing-wife case on p. 47 had no spare duplicate row to repurpose, it was quarantined until the maintainer approved extending `appearance_decisions.py` to support a printed `name` span on `move_fact.new_person` and automatically refresh `dossiers.jsonl.gz`.

**Item 47 (empty-form `chart_subject` scanner blind spot, page-wide mega-dump record, and global audit).**

- The pilot and batch 2 scanner only flagged `region_kind == 'unnamed'`, missing `chart_subject` records whose `name_forms` list was empty. Upgrading the scanner in batch 3 caught **8 retroactive batch 2 records** (7 cross-page continuations merged into their preceding entries, 1 margin generation label `三十世` dropped, plus 1 mislabeled `death_component` fact fixed from `birth`), and across batches 3–6 cleared **63 margin generation and founder labels** plus cross-page continuation and `見上` ("see above") stubs.
- On p. 74, a single empty-form record anchored on `二十五世` acted as a page-wide **mega-dump**, holding 16 facts and 15 links collected from unrelated entries across the whole page; dropping it prevented a structural label from polluting the relationship graph.
- After batch 7 completed, a global SQL invariant check across all 3,349 records confirmed zero remaining empty-form `chart_subject` rows and zero remaining margin labels, and caught **1 missed batch 2 father-in-law row** (p. 34, carrying an office title prefix and his daughter's 1868 death and burial) that had slipped past the batch-level scan.

**Item 48 (branch-level modern wife naming shift at p. 69, physical-book typesetter date slip, and additional surviving layout typos).**

- Reviewing the second half of the volume overturned a rule that had looked book-wide through p. 68: **pp. 17–68 contain zero wives printed with `氏` + given name** (modern wives there drop `氏`), whereas starting abruptly at **p. 69** (pp. 69–134) later branch sections routinely print `配 [clan seat] [surname]氏 [wife's given name]` (**121 distinct real wives**, often also followed by `父 [father]`). Different branch sections inside the same printed genealogy follow different sub-editor conventions; any rule assuming `氏 + 2 characters` means an omitted `父` must check both date era and branch section.
- Crop review uncovered a **physical-book typesetter date error**: one modern wife entry literally prints `一十一八年` ("year 118", a typesetter slip for a 20th- or 19th-century year matching its cyclical stem-branch) on the canonical scan — proof that an impossible date can originate in 1989 lead/phototypesetting rather than OCR. Another chart entry literally prints a mismatched Hangul reading gloss in the source book itself.
- Five more surviving layout/transcription typos were caught across pp. 1–134 and queued for later layout correction: a single Hangul consonant swap in the p. 1 preface, a two-syllable Hangul daughter name split across two runs (so the person record kept only the first syllable), a Hangul reading before `見上` misread as Hanja, and a dropped leading `一` on a 1966 birth year.

**Item 49 (burial ditto `父同`, non-chart front/back matter non-people, and quarantining genuine ambiguities).**

- Chart review in batches 3–6 turned up four more subtle extraction traps: a burial ditto `父同` ("same burial place as father", parallel to `右同`) misread as a father-in-law person; a fake `parent` record sliced from the final two characters of a modern wife's `氏 + given name` string; a clan-seat phrase extracted as a separate person; and the sole `alternate_name`-only record in the entire database.
- Non-chart front and back matter (unnumbered front grave-photo plates, pp. 1–2 preface, pp. 135–136 afterword, and the p. 137 compilation committee roster) yielded **27 named individuals** kept `real` under the book-fidelity rule (with ancestor official-title prefixes and a kinship honorific trimmed via `name_span`), while **8 non-people** were dropped: 1 burial-site photo caption, 1 section heading ("Publication Foreword"), and 6 prose collective nouns ("compilation committee members", "our branch kinsmen", "kinsmen", "relatives").
- Running batches 3–7 (1,699 records) with a hybrid quarantine gate — visually verifying every drop, merge, fact move, split name, and empty-form record, running full verification + privacy-register diff + unit tests after every batch, and leaving genuinely ambiguous items `unreviewed` — settled 1,697 records cleanly and isolated only **2 quarantined cases** onto a single consolidated review page (with 25 stratified spot-checks, 5 per batch). The maintainer then approved both recommendations (creating the missing p. 47 wife record via named `new_person` and dropping the p. 136 signature branch title), closing Step 5 with **0 `unreviewed`** rows.

## Impact

- **Misplaced facts resolved and "whose" kinds retired:** All 18 misplaced facts from Lesson 25 (U2) plus 61 more across batches 2–7, the post-batch-7 audit, and Q1 closeout (**79 `move_fact` decisions total**, mostly wife birth/death/burial facts attached to in-law father records, plus a wife's birth attached to her husband) were moved to the person each actually describes. The six "whose" kinds (`spouse_birth`, `spouse_death`, `spouse_burial`, `spouse_education`, `in_law_birth`, `in_law_burial`) and `spouse_rank` were retired in `book-config/fact-kinds.toml` (32 active kinds remain).
- **Privacy register impact (`264 → 267 → 266 → 265 → 264` `open`):**
  - After U2, switching `publish/privacy_register.py` to read `fact_kind = 'birth'` (proven identical on all 1,628 rows before the move) and treating `same_person` as a restricting peer moved three wives born in 1822, 1840, and 1887 from `unplaceable` to `open` (**264 → 267** `open`).
  - After U3, reclassifying the p. 12 index page numbers moved 26 index records from `date-unverified` to `unplaceable` (still **267** `open`).
  - After batch 2 (pp. 27–46), moving wife births off in-law father records moved `open` from **267 → 266**: one father-in-law moved from falsely `open` (dated by his daughter's 1912 birth, which was already on her own record) back to `unplaceable` (`-1`), while two 19th-century wives swapped `open` status off their fathers (net `0`).
  - After batch 3 (pp. 47–66 + retroactive B2 empty-form fix) and batch 4 (pp. 67–86), **8 more wives swapped `open` status off their fathers-in-law** (net `0`), while **2 death-year fragments previously mislabeled as `birth`** were corrected to `death_component`, closing two falsely-open records (**266 → 265 → 264** `open`). Batches 5–7, the post-B7 audit, and Q1/Q2 closeout produced zero further `open` changes (**264** `open`, `942` `dated>1920`, `127` `date-unverified`, `139` `inferred-restricted`, `1,878` `unplaceable`; `3,350` total).
- **Wrong links exposed for Step 7:** Margin generation labels linked as ancestors' "parents" (p. 18), a Hangul reading linked as its own subject's "parent" (p. 34), and a repurposed wife record needing a spouse link (p. 30) are queued for relationship review.
- **Database progress (Step 5 complete, 8 December 2026 JST):** **3,653 active ledger decisions** (`3,661` total, `8` superseded: `3,166` appearance, `184` merge, `145` name_span, `79` move_fact, `79` fact_kind; by source: `2,043` assistant, `1,590` editor_rule, `20` editor). All **3,350** person records on the working edition are settled: **2,977 `real`, 189 `dropped`, 184 `merged`, and 0 `unreviewed`**.

## How it was noticed

1. **Index pages (U3, 902 records):** Grouped by page and pattern (branch table, generation-name headers, page numbers, index entries), reviewed by category, and approved by the maintainer before applying.
2. **Pilot batch (U4, pp. 17–26, 259 records):** A heuristic script flagged duplicate spans (excluding daughter/husband pairs), generation labels and numerals, absorbed date characters, titles inside names, prose mentions, and in-law records holding dates. Scan crops rendered from the cleaned spreads at 180 DPI (2520×1800, matching the layout coordinate space) were assembled into a local HTML review page: 42 cards (16%) flagged for the maintainer.
3. **Batch 2 (U4, pp. 27–46, 489 records):** Switched to 20-page batches with routine name fixes (absorbed date characters and wife titles) listed in a summary table rather than individual cards, and 17 same-page chart-subject duplicates grouped in one summary card. 42 cards + 17 grouped duplicates + 63 routine fixes went to the maintainer, along with one open question on the p. 27 omitted `父`.
4. **Batches 3–7 + global audit (U4, pp. 47–137 + pp. 1–2 + front plates, 1,699 records):** Upgraded the heuristic scanner to include empty `name_forms` regardless of `region_kind`, non-adjacent/numeral absorbed date characters, 12 wife honorific titles, `text_after_ssi`, structural markers, and cross-database duplicate clustering. Each batch was crop-verified, applied, verified (`verify_edition.py` + privacy-register diff + 245 unit tests), and followed by a whole-database SQL invariant audit. The 2 genuinely ambiguous cases, 27 non-chart confirmations, change tables, and 25 stratified spot-checks (5 per batch) were assembled into one consolidated HTML review page delivered locally.

## Root cause

- Index pages and chart margins mix structural labels, headings, and page numbers into the same visual grid as personal names, so extraction passes without page-role awareness treat them as people.
- Page-scoped extraction cannot see the previous page's left edge, so chart entries that wrap across page or column breaks spawn `unnamed` placeholder people.
- A daughter's entry printed as `女` + husband's name genuinely overlaps the husband's name span; naive span-overlap deduplication cannot tell a duplicate record from two people sharing one printed phrase. Conversely, a modern daughter printed as `女` + Hangul given name looks structurally similar to `女` + husband's name to a model reader.
- Name forms point to `source_passages` that can be shared across facts and people, so fixing a name by mutating the existing passage breaks other references.
- Fixed 9-character `配` columns frequently place the first character of a wife's date (either a heavenly stem or a numeral `一`) immediately after her father's two-character name, and an extraction regex that reads 3 characters swallows it.
- Even after whole-book proofing, single visually similar characters (`西` vs. `酉`, or one Hangul vowel), printer omissions and date slips in the source book (`父` dropped in 1989 typesetting, `一十一八年`), and sub-editor naming changes across branch sections surface only when each person's crop is checked in context.
- Extraction passes that leave empty `name_forms` on `chart_subject` rows allow margin labels, continuations, and even whole-page fact dumps to slip past any check that only filters on `region_kind == 'unnamed'`.
- In prose prefaces, afterwords, and photo plates, collective nouns, section headings, place captions, and burial dittos (`父同`) look grammatically like proper-noun spans to a page reader unless filtered by role.

## Fix

- **Schema and ledger (`database/appearance_decisions.py`, 15 tests):** Added zero new tables and one column, `people.review_status` (`unreviewed`, `real`, `dropped`, `merged`), added when the ledger is applied so existing writers using positional inserts continue to work. Supports five decision types: `appearance`, `merge` (with optional `basis`, never deleting rows), `move_fact` (including `new_person` with an optional printed `name` span that creates `ledger-<id>-name`/`-form` rows and atomically refreshes `dossiers.jsonl.gz` beside the edition), `fact_kind`, and `name_span` (creates a new `ledger-<id>` passage verified against `layout_runs`, leaves the original shared passage intact, and records a trimmed wife title as an `honour` fact when none exists).
- **Idempotency fix:** Updated `name_span` validation in `database/appearance_decisions.py` to accept an already-applied `name_span` (`names.source_passage_id == 'ledger-' + id` and `text` present in `name_forms`) even when `from_text` is specified, and added regression tests in `database/test_appearance_decisions.py`.
- **Refusal and receipts:** Unknown IDs, missing people, name spans that do not match the printed layout, or a second decision on the same item without `supersedes` abort with nothing written. Every apply writes a receipt with before/after database SHA-256 hashes, decision counts by type and source, and the ledger SHA-256.
- **Privacy register update (`publish/privacy_register.py`):** Reads `fact_kind = 'birth'` when present (falling back to labels on older editions) and treats `same_person` links as restricting peers. Relative labels map to `unmapped` until a ledger `move_fact` gives them their plain kind.
- **Heuristics and global invariants (batches 3–7):** Exclude daughter/husband shared spans from duplicate flags; check **all records with empty `name_forms`** regardless of `region_kind`; flag margin generation/founder labels, numerals, `見上` stubs, and `父同` burial dittos; check all 3-character father-in-law names ending in a heavenly stem *or* numeral regardless of `run_index` adjacency; distinguish branch-section modern wife naming (`氏` + given name on pp. 69–134) from 19th-century omitted-`父` cases; match `pdftoppm` rendering DPI (180 DPI → 2520×1800) to the layout coordinate space; and run a whole-database SQL invariant audit after the final batch.
- **Queued follow-ups:** The 7 surviving layout/transcription typos across pp. 1–134 are queued for layout corrections; wrong/missing links exposed during appearance review are deferred to Step 7; cross-page identity linking (the same person printed in two places) is next in Step 6.

The ledger code and tests belong to a later release stage of this repository.

## Lesson

Keep every review decision in an append-only ledger and never delete rows. A merged or dropped appearance stays in the database with its `review_status` and reason, so every change is auditable and reversible — and test idempotent re-application with every optional validation field (`from_text`, `title`) enabled.

Handle index pages as their own class before starting chart review. Nearly one-third of the book's appearances (902 of 3,349) lived on the index pages, and reviewing them by category cleared 104 non-people and 70 misclassified page numbers in one pass.

Never mutate a shared passage to fix a name. Create a new ledger-owned passage checked against the exact printed runs, keep the original passage intact, and preserve any trimmed title as an honour fact so no printed detail is lost.

Check `unnamed` records against the left edge of the previous page before treating them as missing people. In vertical right-to-left charts, wrapped entries routinely land at the top-right edge of the next page and spawn duplicate `unnamed` placeholders.

Use both scan geometry and branch-specific historical convention to distinguish scan loss from a source-book typesetter omission or printer error. Even spacing at the standard column pitch rules out faded ink, and checking the entire book reveals when different branch sections inside the same printed volume follow different modern naming rules (`氏` dropped on pp. 17–68 vs. `氏` + given name on pp. 69–134).

Never rely on `region_kind == 'unnamed'` alone to catch empty-form records, and always run a whole-database SQL invariant audit after the final batch. Empty-form `chart_subject` rows hid continuations, margin labels, and a page-wide mega-dump, and the final global audit caught one remaining batch 2 father-in-law holding a wife's death and burial.

Audit the privacy register after every review batch, not just at the end. Moving wife births off father-in-law records and fixing death fragments mislabeled as births both opened wives who belonged open and closed falsely-open records across batches 2–4 (`267 → 266 → 265 → 264`).

Decide early whether non-family figures in biographies and named individuals on front/back matter belong in the database, quarantine genuinely ambiguous edge cases onto one consolidated review page instead of guessing, and record honestly when planned spot-checks were skipped.

## Evidence

- The step 5 plan and progress log (`U1–U5`, 7–8 December 2026 JST).
- The step 5 technical run record (`database/runs/2026-12-08-step5-appearance-review.md`), typesetting/structure research note (`research/2026-12-08-typesetting-and-structure-notes.md`), and compounded learning (`docs/solutions/workflow-issues/appearance-review-ledger-invariants-and-branch-naming-shifts.md`), kept in the private repository.
- The appearance review ledger (3,653 active decisions, 3,661 total with 8 superseded) and apply receipts on the working edition (`3,350` dossiers).
- Test suites: 117 database tests and 129 publish tests passing; `verify_edition` passing; stage-1 and stage-2 dry leak gates passing with 0 findings.
- No model API calls were made for U1–U5; all review and ledger work ran in coding-assistant sessions.
