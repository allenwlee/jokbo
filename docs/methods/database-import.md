# Database import

This step is optional. It loads the reviewed layout into a SQLite database so the book can be searched and queried: who appears where, which facts each entry states, and which links between people have been proposed or checked. Every record points back to the exact printed text it came from.

## Appearances, not people

The database is built around **person appearances**. An appearance is one mention of a possible person in one place in the book: a chart cell, a name inside a relative's entry, an index line. The same historical person usually appears several times, for example once in a chart cell, once in the index and once as a parent named in a child's entry. Those are separate appearances until someone shows, from the source, that they are the same person.

This matters because:

- names repeat across generations and branches, so matching by name merges different people;
- a fact belongs to the passage that states it, and two passages can disagree;
- a merge made too early is hard to undo, while two separate appearances can always be linked later.

A **person candidate** is an appearance that a script or model proposed and nobody has reviewed. Treat every candidate as unconfirmed.

## Schema

`pilot/schema.sql` is the base. `database/schema-extension.sql` is applied on top of it in a new database: it renames three tables and adds five.

| Table | What it holds |
|---|---|
| `source_assets` | The exact bytes of the scan, cleaned spreads, layout and page map, with file type and SHA-256. |
| `spreads` | One row per opening, with its scan and layout asset and canvas size. |
| `layout_runs` | Every positioned text run, addressed by opening and run index, with text, position, style, pitch and size. A run is not a person. |
| `source_passages` | Pages, regions, entries and other passages, with printed page number, book-order sequence, scan side, bounding box and coordinate space, review status. |
| `passage_runs` | Which runs (and which character offsets in them) make up a passage. An entry can span several runs or openings. A trigger rejects offsets past the end of the run. |
| `passage_links` | Links between passages, such as a heading and the entries it covers, or a possible continuation of an entry onto the next page. Each has a review status. |
| `people` | One row per appearance ID. |
| `names`, `name_forms` | Names attached to an appearance, each form with its script, kind and source passage. |
| `facts` | Claims about an appearance: birth, death, burial, residence, courtesy name and so on, with the original text, the date as written, cycle year, calendar and review status. |
| `relationships` | Proposed or checked links between appearances, with their basis, original label, review status and optional rule ID, rule version and evidence reference. |
| `places` | Place records, with coordinates only when a source passage supports them. |
| `assets` | Images associated with an appearance, with the subject's box and an identity confidence. |

`database/dossier_views.sql` adds two views: `dossier_entries` (each appearance with its entry text and page) and `birth_year_claims` (each dated birth fact with its review status and source passage).

Coordinates always say which space they are in. Layout runs use the cleaned opening with its top-left origin. Raw-scan page records say `original_scan_pixels` and keep the page-map transform. Never mix the two.

In a `relationships` row of type `parent`, the first person is the child and the related person is the parent.

## Review status is part of every claim

A fact, name, passage, link or relationship carries its own `review_status`. Values used in this project:

| Status | Meaning |
|---|---|
| `unreviewed_candidate` | Created by a deterministic script; not looked at. |
| `geometric_proposal` | Grouped by position on the page (rows, columns, rules); not looked at. |
| `model_proposal` | Proposed by a vision or language model reading the page; not looked at. |
| `focused_review_proposal`, `gap_review_proposal`, `sparse_review_proposal` | Proposed by a later, narrower model pass over specific entries or gaps; still proposals. |
| `proposed` | Proposed by hand; not yet checked. |
| `layout_checked` | Checked against the printed layout by a person. |
| `family_supplied` | Supplied by a family member, not printed in the book. Keep it distinct from the print. |

Name forms also have a `form_kind`: `printed`, `person_supplied`, `family_supplied`, `documented`, `editorial_reading` or `generated_romanization`.

In the Lee edition, 3,793 of 4,732 fact records and 1,576 of 1,580 relationship records were still `model_proposal`. Some facts repeat one statement from two sources, so counting birth rows double-counts some appearances. When a printed date and a family-supplied date disagree, keep both; a query for one person's birth year must not count them as two people.

## Run it on the practice book

From the repository root, with `JOKBO_BOOK_CONFIG` set as in the quickstart:

```sh
python database/ingest.py work/book.sqlite
python database/candidate_people.py work/book.sqlite work/candidates.sqlite work/candidates.json
python database/candidate_embedded.py work/candidates.sqlite work/embedded.sqlite work/embedded.json
python database/chart_rules.py work/candidates.sqlite work/chart-rows.json
python database/group_entries.py work/candidates.sqlite work/entries.sqlite work/entries.json \
  --measurements work/chart-rows.json
```

What each step does:

1. `ingest.py` checks the layout and scan fingerprints against `examples/synthetic-book/manifest.json` and the page map, then writes a new database with 3 spreads, 6 page records and 37 layout runs. It refuses to overwrite an existing file, and removes a partial output on failure.
2. `candidate_people.py` proposes name candidates from large chart-name runs: 11 on the practice book, 10 introduced by an entry marker (子 or 女) and 1 found by a Hanja name sitting next to a Hangul reading. It creates no facts or relationships.
3. `candidate_embedded.py` adds names found after a spouse marker (配) or a father marker (父): one spouse designation and `正植` on the practice book. A spouse designation keeps its clan and place wording as printed; it is not a modern full name.
4. `chart_rules.py` measures the horizontal rules between generation rows on the scan, for the chart pages set in the configuration.
5. `group_entries.py` groups runs into proposed entries using those rows: 12 on the practice book, plus one `possible_continuation` link for an entry that continues from printed page 2 to page 3.

Each command prints a JSON receipt with start and end times (JST), input and output SHA-256, counts, the models used (none for these steps) and known limits. Keep the receipts. Every output must be a new file; the scripts refuse to replace one.

Look at the result:

```sh
sqlite3 work/entries.sqlite "select relation_type, count(*) from passage_links group by 1;"
# contains|11
# possible_continuation|1
```

## On a real book

- Import only the reviewed layout. The PDF's extracted text can duplicate or reorder vertical text.
- Do not substitute a different layout revision: positions and review decisions are tied to one revision's hash.
- Model-assisted stages that read page images and propose facts and relationships come after these steps. Record provider, model, prompt and cost for each, and import their output as `model_proposal`.
- Relationship inference needs the chart geometry and source-backed review. On one Lee calibration page, 2 of 10 proposed parent choices were wrong.
- Dates are recorded as written. `database/claim_dates.py` reads year, month and day precision from a literal Hanja date; it does not convert calendars. It keeps a three-digit year as written, because some genealogies record early ancestors with years below 1000. A three-digit year can also be a four-digit year that lost its leading 一, so it is checked, not trusted.

## Reading facts from an entry

The checks below come from [years lose their leading 一](../../journal/lessons/2026-11-28-221257-years-lose-their-leading-one.md). In the Lee book they found nine wrong dates, all of which had passed import.

1. **Join the entry first.** Put the entry's layout runs together in reading order, across column, gutter and page breaks, with `entry_columns.join_runs`. Extract facts from the joined text and keep every run each fact covers (`entry_columns.runs_for`). A date that starts at the foot of one column often ends at the top of the next: 丙戌一 | 九四六年七月二日卒. Read one run at a time, its year becomes 946.
2. **Check every date statement** with `entry_columns.date_statements`, which calls `claim_dates.check_date`. Re-read the scan for any statement it flags:
   - `dropped-leading-one`: a three-digit year whose cycle-year label fits the year plus 1000 (戊戌九五八 is 1958, because 958's label is 戊午);
   - `short-year-unconfirmed`: a three-digit year with no label to confirm it. It may be genuine; check the scan and the column length;
   - `cycle-mismatch`: the cycle-year label (戊戌, 癸卯…) fits neither reading of the year;
   - `year-length`: a year of one, two, or five or more numerals;
   - `no-event-marker`.

   Take the fact type from the closing 生 (birth) or 卒 (death), not from a model's label.
3. **Count characters per column.** Entry text is set on a fixed grid. In the Lee book a full column held eight characters on the chart pages checked, and nine on some others. `entry_columns.short_columns` flags any column but an entry's last whose length differs from the grid. This is the only check that sees a dropped 一 inside a month or day: 十一月 read as 十月 is still a valid month.
4. **Tie facts to entries, not to labels.** A generation label such as 二十四世 heads a chart row; it is not a person. Facts after the spouse marker 配 belong to the spouse, and those before it to the entry's subject.
5. **Keep a golden set.** `database/test_entry_columns.py` holds printed text from hard cases: what the reader returned and the correct dates. Add your own book's hard cases there, and run the set after any change to reading or extraction.

```sh
python -B -m unittest discover -s database -p 'test_claim_dates.py' -v
python -B -m unittest discover -s database -p 'test_entry_columns.py' -v
```

## Reviewing appearances with a ledger

Once facts have controlled kinds, every proposed appearance in `people` is checked against the scan and recorded in an append-only ledger (`database/reference/appearance-decisions.json`, applied by `database/appearance_decisions.py`). Applying the ledger adds one column (`people.review_status`: `unreviewed`, `real`, `dropped`, or `merged`) and zero new tables, writes a receipt with before/after SHA-256 hashes, and never deletes rows.

Nine decision types cover appearance review, cross-page identity linking, kinship verification, and date overrides:

| Type | What it does |
|---|---|
| `appearance` | Marks a `person_id` `real` or `dropped` with a reason and source (`editor`, `editor_rule`, or `assistant`). |
| `merge` | Marks a same-spot extraction duplicate `person_id` `merged` and adds a `same_person` relationship to `into` (with an optional `basis`). |
| `move_fact` | Reassigns a misplaced fact to the person it actually describes (creating a new unnamed or named `editor-*` record if needed, and refreshing `dossiers.jsonl.gz` beside the edition) and updates its `fact_kind`. |
| `fact_kind` | Overrides one fact's kind after the text rules run (for example, index page numbers misread as `age` or `birth`). |
| `name_span` | Corrects a name's printed runs by creating a new `ledger-<id>` passage verified against `layout_runs`, leaving any shared passage intact and turning a trimmed wife honorific title into an `honour` fact if none exists. |
| `identify` | Links two verified `real` appearances of the same historical person across pages via `relationships(relationship_type='same_person')`, keeping both `review_status = 'real'` and refusing conflicting verified 4-digit birth years unless explicitly overridden. |
| `relationship` | Confirms an existing `model_proposal` link or adds a verified `ledger-*` `parent`/`spouse`/`sibling` link with `original_label` (`子`/`女`/`父`/`配`), optional rule provenance (`inference_rule_id`, `inference_rule_version`, `inference_evidence_ref`), and optional unnamed `new_person` creation (refreshing `dossiers.jsonl.gz`). Refuses dropped/merged endpoints, self-parenting across `same_person`, and parent cycles. |
| `reject_relationship` | Marks a wrong or noisy model proposal `review_status = 'rejected'` without deleting the row (or retracts a superseded `ledger-*` link when paired with `supersedes`); `publish/privacy_register.py` ignores rejected links. |
| `date_override` | Overrides structured date columns (`recorded_date`, precision, certainty, calendar, era, cyclical year, leap flag, Gregorian day bounds) on scan-verified truncations, cross-page wraps, or printed-book typos while keeping `original_text` and `date_as_written` immutable; replayed automatically by `database/normalize_dates.py`. |

Lessons from the Lee book ([reviewing person appearances against the scan](../../journal/lessons/2026-12-08-133500-reviewing-appearances-against-the-scan.md)):

- **Settle index pages as one class first.** Index tables mix branch names, column headings, generation-name headers, and page numbers into the same grid as personal names.
- **Do not treat daughter + husband shared text as a duplicate.** A daughter printed as 女 followed by her husband's name shares printed runs with the husband's record; they are two people.
- **Flag margin generation labels and numerals.** Row headers in the form `<generation>世<column>` can be misread as people and linked as ancestors' parents.
- **Check `unnamed` *and* empty-form `chart_subject` records against the preceding page's left edge and page margins.** Entries that wrap across a page or column break create continuation placeholders, and empty-form `chart_subject` rows can also hide margin generation labels or page-wide fact dumps.
- **Check wife entries for sliced `<surname>氏` fake parents, all absorbed date characters, omitted `父`, and branch-level naming shifts.** Fixed-grid `配` columns can push a heavenly stem or a leading year numeral (`一`) onto the father-in-law's name regardless of run-index order; and different branch sections inside the same printed book can follow different modern conventions (dropping `氏` in earlier branches, retaining `氏` + given name in later branches), so check both date era and branch section before automating a rule.
- **Filter non-chart front/back matter and burial dittos, and quarantine genuine ambiguities.** Photo captions, section headings, prose collective nouns, and burial dittos (`父同`, "same burial place as father") are extracted as people unless checked by role. When running multi-batch review, quarantine ambiguous cases onto one consolidated review page (with stratified spot-checks) and run a whole-database SQL invariant audit after the final batch.
- **Put every fact on the person it describes.** Move misplaced facts first and retire "whose" kinds (`spouse_birth`, `in_law_birth`, etc.) so the privacy register can read `fact_kind = 'birth'` directly — and recheck the privacy register after each batch, since moving wife births and fixing mislabeled death fragments can both open wives and close falsely-open records.

## Identifying people across pages

Once appearances are settled, link repeated appearances of the same person across pages using `identify` decisions (0 new tables, 0 new columns) and verify distinct-person counts via connected components over `relationships(relationship_type='same_person')` (`database/verify_edition.py`). Lessons from the Lee book ([identifying the same person across pages](../../journal/lessons/2026-12-08-185000-identifying-people-across-pages.md)):

- **Parse `見上`/`見下` directly from `layout_runs`.** Fact extraction missed 79 of 214 printed cross-reference runs; joining `layout_runs` via `passage_runs` in one bulk query recovers all of them cleanly.
- **Anchor `早見表` index matching on `(x, y)` column geometry, never global name lookup.** Shared generation names plus index-vs-chart Hanja variants create silent homonym traps if matched globally; column bottom page numbers (`y > 1550`), parent/child chains, and the `現住所` residence band (`y ≈ 1518–1650`) resolve both index links and front/back-matter prose cleanly while exposing leftover index duplicates and non-people.
- **Keep `identify` separate from `merge`, and never link unreferenced homonyms.** Only link repeated chart names without a `見上`/`見下` pointer when explicit adoption notes (`系…后` / `生父…`) or lineage prove the same person. Dry-validate every review batch through `appearance_decisions.check()` before generating side-by-side scan review cards, and diff `publish/privacy_register.py` after apply to verify `open` stays unchanged.

## Verifying kinship from chart geometry

Once cross-page `same_person` links exist, verify parent–child, spouse, and in-law-father links using scan-measured horizontal rules (`database/runs/chart-row-measurements.json`) and right-to-left column alignment rather than trusting page-scoped model guesses (`database/verify_edition.py::check_kinship`). Lessons from the Lee book ([verifying kinship from chart geometry instead of model guesses](../../journal/lessons/2026-12-08-200500-verifying-kinship-from-chart-geometry.md)):

- **Reject noisy model proposals in place (`reject_relationship`) and verify rule provenance.** Page-scoped readers got 45% of relationships wrong (index dumps, inverted `父 → wife` and `child` rows, dropped/merged endpoints, and wrapped children attached to the wrong branch head). Mark wrong links `rejected` without deleting rows and ignore `rejected` links in downstream tools (`publish/privacy_register.py`).
- **Check both halves of every spread for generation labels, and do not cap cross-page lookback.** A spread can switch generation bands mid-spread (left-hand page printing its own right-margin `N世` column), and prolific branches can leave upper rows empty for 6+ pages. Always check `G(prev) + 1 == G(cur)` and keep children sitting to the right of a new `見上` branch head under the previous page's leftmost father.
- **Check the preceding column before treating `生父` as an adoption.** Fixed-width wife entries routinely wrap the closing `生` of a birth date onto the top of the wife's father column (`日 | 生父…`).
- **Check which row is the daughter on traditional `女 + husband` entries, and enforce a parent DAG check.** Keep `original_label = '女'` on the Lee daughter (creating an unnamed `editor-*` daughter for single-row `女 + husband` entries) and refuse self-parenting or cycles across `same_person` components.
