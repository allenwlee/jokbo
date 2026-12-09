# Project journal

This journal records how one family's printed genealogy was turned into a searchable digital edition and a database, between 18 and 25 November 2026. It lists every stage, the models and services used, what they cost, and every documented mistake: how it was found, what it affected and what fixed it.

The book is the 1989 Anseong Lee genealogy (jokbo, 족보) of the Jangsu branch. It is a printed volume of 137 numbered pages, set mostly in Hanja (Chinese characters used in Korean writing) with some Hangul (the Korean alphabet). Most of it is family charts, read top to bottom and right to left.

The journal is for two kinds of reader: a person or family planning to digitize their own genealogy, and an AI agent doing that work for them. If you are starting a similar project, read the lessons before you start. Most of them cost little to prevent and a lot to find later.

All times are Japan Standard Time (JST, UTC+9).

## How to read this journal

- The [stage log](#stage-log) below is in date order. Each day links to the lessons that came out of it.
- Each [lesson](lessons/) follows the same shape: Summary, Impact, How it was noticed, Root cause, Fix, Lesson, Evidence. This is a "blameless" format: it describes what the process allowed to happen, not who made the mistake.
- [Costs and models](costs-and-models.md) lists every recorded model, provider, cost and timing, and every gap where nothing was recorded.
- The [coverage table](#coverage-of-the-64-documented-mistakes) maps each of the 64 documented mistakes and challenges to its lesson.

The Evidence section of each lesson names the internal records it draws on, such as "the conversion work log" or "the run record for the grouping trial". Those records stay in the project's private repository, because they contain family data. The figures in this journal are copied from them.

### Privacy in this journal

People born in 1920 or earlier appear here in full, with names and page numbers. Anyone else, including anyone whose birth year is missing or not yet verified, appears only as a short glyph or reading needed to explain a lesson, with no page number, date or relatives. Counts and costs include everyone, but no figure points to one such person. The person who ran this project is called "the maintainer" throughout.

## Stage log

### 18 November: research and planning

- Researched how Korean family and state records could be used to check the genealogy. Checked a family tradition against the Goryeosa, the official history of the Goryeo dynasty, and recorded the clan's modern census ranking.
- Saved the scanned book and an English translation of its prose sections in the project repository. Saving the scan in the repository's history is where the [publishing lesson](lessons/2026-11-27-131423-publishing-without-leaking.md) begins.
- Drafted the database plan: one permanent identity for each person, a source location for every fact, and an English PDF that keeps the book's original page order and charts. Start with three sample openings (pairs of facing pages) before the whole book.
- Models and costs: not recorded.

### 18–20 November: six-page pilot

The commits do not date this work exactly.

- Built English and bilingual pilot PDFs and a small SQLite database (eight tables) for six printed pages in three openings. The pilot held 73 person records.
- Tesseract OCR (optical character recognition) produced the first text. An attempted OpenAI `gpt-5-mini` reading failed with an "insufficient credits" error. Follow-up readings were done by the coding assistant looking at images in the conversation. Later vision calls went through OpenRouter.
- Lessons: [provider failures](lessons/2026-11-27-131403-provider-failures-and-fallbacks.md), [what was never recorded](lessons/2026-11-27-131418-what-was-never-recorded.md).

### 20 November: renderer, page audit and the 60-opening review

- 14:22: added a reusable renderer that turns a reviewed layout file into a searchable PDF, with a made-up example layout.
- 15:09: started the draft plan for an open-source release, and began collecting notes for it.
- Audited the OCR of all 143 page sides with Gemini 2.5 Flash-Lite, recovering 16 failed responses with Gemini 2.5 Flash. Cost US$0.205. The audit missed all six characters planted as a test.
- Mapped the page geometry: 10,383 candidate text regions and 4,058 candidate ruled lines across 72 openings.
- First Qwen3-VL 235B crop-reading pass on 61 openings: US$0.512. A second, independent reading of the final 60 openings: US$0.572. A third-reading adjudication of 2,503 disputed regions with `google/gemini-3-flash-preview`: US$1.257.
- 18:30: first 60-opening proof. The session ran overnight.
- Lessons: [whole-page passes](lessons/2026-11-27-131405-whole-page-passes-miss-silently.md), [multi-image prompts](lessons/2026-11-27-131406-multi-image-prompts-swap-crop-ids.md), [misplaced crops](lessons/2026-11-27-131401-misplaced-crops-mislead-every-reader.md), [small strokes](lessons/2026-11-27-131407-small-strokes-circles-and-digits-drop-out.md).

### 21 November: screens, placement and the physical book

- 08:19: proof 243, about 14 hours after the first proof. No breakdown of that time exists.
- Ran narrow checks one after another: stroke counts in page references, the right-edge generation labels, isolated ink, cycle-year dates, and Hanja names against their Hangul readings. Each found errors the earlier checks had missed.
- Found that the PDF's hidden search layer makes text extraction return some characters twice.
- Fixed crowded glyphs in the closing prose across several proofs.
- Two model rereads of one blurred character invented explanations. The maintainer then checked the printed book for the readings no scan could settle.
- 15:15: saved the research and conversion work.
- Lessons: [small strokes](lessons/2026-11-27-131407-small-strokes-circles-and-digits-drop-out.md), [PDF text layers](lessons/2026-11-27-131410-pdf-double-text-layer.md), [renderer window](lessons/2026-11-27-131412-renderer-measuring-window.md), [invented explanations](lessons/2026-11-27-131409-models-invent-explanations.md), [the physical book](lessons/2026-11-27-131422-the-physical-book-settles-what-scans-cannot.md), [what was never recorded](lessons/2026-11-27-131418-what-was-never-recorded.md).

### 22 November

No work is recorded for this day.

### 23 November: review tooling, the full crop pass and the final draft

- 10:11: planned the review tooling. A review ledger (one record per finding, with its evidence) imported 2,903 findings.
- Tried parallel workers and three ways of reaching Qwen3-VL (OpenRouter automatic routing, OpenRouter pinned to DeepInfra, DeepInfra directly). All trial costs were below one US cent each.
- Read every region of the book once: 1,708 crop boards, 9,844 regions. Gemini 2.5 Flash-Lite hit rate limits after 312 boards and Qwen3-VL read the rest. Cost US$0.583.
- Tested crop boundaries on a sample, reread the 59 unreadable regions, and reread all 2,074 disagreements with wider crops (US$0.193).
- The maintainer set editorial rules for the 鎭/鎮 variant and for the two uses of the circle mark.
- A third, in-context reading of the 475 remaining disagreements settled 455 from the scan, with no model calls. The maintainer supplied readings for 16 of the 20 left open.
- Rebuilt the digital draft (72 openings, 15 editorial notes), compared every opening with the scan, fixed the reversed fallback font order and the oversized notes font. The maintainer designated the result as the final original-language edition.
- 15:17 and 23:15: saved the review workflow and the reviewed draft.
- Lessons: [provider failures](lessons/2026-11-27-131403-provider-failures-and-fallbacks.md), [misplaced crops](lessons/2026-11-27-131401-misplaced-crops-mislead-every-reader.md), [small strokes](lessons/2026-11-27-131407-small-strokes-circles-and-digits-drop-out.md), [variant and circle rules](lessons/2026-11-27-131408-variant-and-circle-rules.md), [whole-book proofing](lessons/2026-11-27-131411-whole-book-proofing-and-duplicate-runs.md), [fonts](lessons/2026-11-27-131402-font-order-and-font-embedding.md), [the physical book](lessons/2026-11-27-131422-the-physical-book-settles-what-scans-cannot.md).

### 24 November: endnotes, archives and the database

- Chose the endnote marker and drafted 480 endnotes with 926 links. Found that the circle rule was contradicted by text already locked.
- Found full-size household-register images behind an archive catalog's thumbnails.
- Built the SQLite layout foundation from the locked edition: 72 openings, 143 page records, 9,842 text runs, no people yet. Its run record was reconstructed afterwards.
- Calibrated person extraction with eight model requests (US$0.087). The answers passed every substring check and were still wrong about who was a person. None was imported.
- Created 1,190 person candidates with fixed rules, then 421 more from spouse and father phrases: 1,611 unreviewed appearances.
- Hand-mapped one sample page, built a small reference set, and grouped chart entries by measured ruled lines. The reference set and its evaluator both had errors.
- Tested page-level extraction on six pages and tightened the importer.
- 21:57–22:18: whole-book database edition. 686 requests, US$3.068. Result: 3,349 source-located appearance dossiers, 4,732 fact claims and 1,580 relationship claims, all marked as proposals. An offline replay reproduced the database byte for byte.
- 21:50–22:21: saved each database stage and published the edition internally.
- Lessons: [variant and circle rules](lessons/2026-11-27-131408-variant-and-circle-rules.md), [archive thumbnails](lessons/2026-11-27-131419-archive-thumbnails.md), [what was never recorded](lessons/2026-11-27-131418-what-was-never-recorded.md), [source-matched text](lessons/2026-11-27-131404-source-matched-text-is-not-a-person.md), [whole-page passes](lessons/2026-11-27-131405-whole-page-passes-miss-silently.md), [testing the reference](lessons/2026-11-27-131415-testing-the-reference-and-the-evaluator.md), [code review scope](lessons/2026-11-27-131416-code-review-scope.md), [two page numbers](lessons/2026-11-27-131414-two-page-numbering-systems.md), [grouping trial](lessons/2026-11-27-131413-grouping-trial-crash-and-skipped-pages.md), [person ID scope](lessons/2026-11-27-131417-reader-person-id-scope.md), [provider failures](lessons/2026-11-27-131403-provider-failures-and-fallbacks.md).

### 25 November: why the record begins in 1592

- Researched why the book's dated entries begin with Lee Saeng (李笙), born in 1592, the year the Imjin War began. Turned the research into a narrated, map-animated short video in English and Korean.
- Narration used OpenAI `gpt-4o-mini-tts`, checked by transcribing it back with `whisper-1`. Frames were drawn locally with Pillow and joined with `ffmpeg`. Narration in both languages cost "well under one US dollar"; the exact figure was not recorded.
- 17:45: saved the research and the video pipeline.
- Lessons: [text-to-speech](lessons/2026-11-27-131420-text-to-speech-pronunciation.md), [video pipeline paths](lessons/2026-11-27-131421-video-pipeline-hard-coded-paths.md).

### After the log: preparing this public repository

On 27 November, planning for this public repository found several ways family data could leak, starting with the scans saved in the working repository's history. That stage has its own lesson: [publishing without leaking](lessons/2026-11-27-131423-publishing-without-leaking.md).

### 28 November: auditing dates in the database

- A query for birth years found nine fact records with three-digit years, such as 0958. Every one is a four-digit year in the book. The 一 was lost at a column, gutter or page break, or skipped by the reader in mid-column. The same audit found deaths stored as births and dates attached to generation labels.
- Added the date checks, the column join and a golden set of the checked cases. The database records themselves were not yet corrected.
- Lesson: [years lose their leading 一](lessons/2026-11-28-221257-years-lose-their-leading-one.md).

### 30 November and 7 December: sorting facts into kinds

- 30 November: the readers had labeled the book's 4,732 facts with 158 different strings. Each label was mapped to one kind in a shared list of 40, with the label kept beside it, and a 300-row reference sample was frozen for a person to check.
- 7 December: the coding assistant read all 300 sample rows and flagged 64. The maintainer answered six questions about the list and set five rows by hand. The large labels were right in every sampled row; several small labels mixed kinds, and 大卒 ("university graduate") had been stored as a death. Rules on the printed quote now settle what a label cannot. The working database agrees with the reviewed sample on 275 of 300 rows, up from 233.
- The review also found 18 facts stored on the wrong person, and decided that a fact belongs on the record of the person it describes rather than in a kind that says whose it is. Moving them is the next step.
- Models and costs: no model API calls; the review was done in a coding-assistant session.
- Lesson: [a model's label is not a kind](lessons/2026-12-07-195057-a-label-is-not-a-kind.md).

### 7–8 December: reviewing person appearances (ledger, misplaced facts, index pages, and whole-book scan review across batches 1–7)

- 7 December: built the append-only appearance review ledger (`database/appearance_decisions.py`, 1 column `people.review_status`, 0 new tables). Moved all 18 misplaced facts to the person each describes, retired the six "whose" kinds and `spouse_rank` (32 active kinds), and updated `publish/privacy_register.py` to read `fact_kind = 'birth'` and treat `same_person` as a restricting peer. Three wives born in 1822, 1840 and 1887 moved from `unplaceable` to `open` (264 → 267 open on the working edition).
- 8 December: classified all 902 index-page records (pp. 3–16) as one class: 798 `real` and 104 `dropped` (generation-name patterns, headers, branch names, page numbers read as names, and 諱), plus 72 `fact_kind` overrides fixing all 40 `age` facts and 30 p. 12 "births" to `page_reference`.
- 8 December (pilot, pp. 17–26): reviewed 259 records (243 `real`, 8 `merged`, 8 `dropped`; 42 cards flagged, 16%). Added `name_span` decisions (creating a new `ledger-<id>` passage without mutating shared passages, preserving trimmed wife titles as `honour` facts) and optional merge `basis`. Established the principle that historical figures named in biographies stay `real` ("the database preserves every detail the book prints, not only family").
- 8 December (batch 2, pp. 27–46): switched to 20-page batches with routine name fixes listed in a summary table. Reviewed 489 records (450 `real`, 37 `merged`, 2 `dropped`; 574 new decisions including 18 moved facts and 67 `name_span` fixes). Resolved 12 cross-page/continuation `unnamed` placeholders, 17 same-page chart-subject duplicates, 4 fake wife-surname `parent` records, a source-book typesetter omission of `父` verified by column pitch and period naming rules, 12 non-adjacent/numeral absorbed date characters, and a `name_span` re-apply idempotency bug when `from_text` is present. Moving wife births off father-in-law records moved the working edition's privacy register from 267 → 266 `open`.
- 8 December (batches 3–7, global audit, and closeout — pp. 47–137, pp. 1–2 preface, unnumbered front plates): reviewed all 1,699 remaining records across five sequential batches (crop-verified, tested, and privacy-checked after every batch) plus two retroactive batch 2 cleanups caught by the upgraded empty-form scanner (8 superseded rows) and post-batch-7 global SQL audit (1 father-in-law row holding a wife's 1868 death and burial). Uncovered a branch-section naming shift starting at p. 69 (121 modern wives printed with `氏` + given name vs. 0 on pp. 17–68), a physical-book typesetter date slip (`一十一八年`), a p. 74 mega-dump record on `二十五世` holding 16 facts and 15 links, burial ditto `父同`, and 8 non-chart non-people (photo caption, preface heading, and 6 prose collective nouns) while keeping 27 front/back-matter named people `real`. The 2 quarantined edge cases were settled by the maintainer (extending `appearance_decisions.py` with named `new_person` + automatic `dossiers.jsonl.gz` refresh for a missing p. 47 wife, and dropping a p. 136 signature branch title). Privacy register settled at **264 `open`** (`267 → 266 → 265 → 264`: 10 wives swapped `open` off fathers across batches 2–4; 3 falsely-open records closed). **Step 5 complete:** **3,653 active ledger decisions** (`3,661` total, `8` superseded) across **3,350** appearances — **2,977 `real`, 189 `dropped`, 184 `merged`, 0 `unreviewed`**.
- Models and costs: no model API calls; done in coding-assistant sessions.
- Lesson: [reviewing person appearances against the scan](lessons/2026-12-08-133500-reviewing-appearances-against-the-scan.md).

### 8 December: identifying people across pages

- Extended the append-only ledger (`database/appearance_decisions.py`) with a sixth decision type, `identify`, that writes `relationships(relationship_type='same_person')` while keeping both appearances `review_status = 'real'` and refusing conflicting verified 4-digit birth years (0 new tables, 0 new columns). Added a connected-component identity census (`distinct_real_people`, `same_person_links` by kind, `largest_identity_component`) to `database/verify_edition.py`.
- Parsed all **214** printed chart `見上`/`見下` runs directly from `layout_runs` (recovering 79 not extracted into `facts.page_reference`) and read the 12-page `早見表` quick-find index (pp. 5–16) using `(x, y)` column geometry, `現住所` residence bands, and bottom chart page numbers (`y > 1550`). Auto-applied **775** exact `editor_rule` links (102 reciprocal `見上`/`見下` pairs + 673 exact `早見表` matches).
- Presented all **150** remaining proposals — **38** retroactive Step 5 index cleanups caught by column geometry (3 non-people + 35 same-run duplicate extractions), **4** non-exact `見上`/`見下` pairs, **12** printed chart adoption pairs (leaving ~82 unreferenced repeated chart names unlinked as verified homonyms), **70** `早見表` and p. 3 branch-table edge cases (preventing homonym traps and logging 3 surviving index layout typos + 17 printed-book spelling discrepancies), and all **26** front/back-matter links (grave plates, preface, afterword, committee) — plus **20** random spot-checks on one consolidated HTML review page with side-by-side 180-DPI scan crops. The maintainer approved all proposals.
- **Step 6 complete:** **2,939 `real` appearances** resolved into **2,052 distinct real people** via **887 `identify` links** (`1,106` total `same_person` links including 219 Step 5 merges; largest component = 6 appearances; 18 index rows legitimately unlinked: 17 sibling-branch founders on p. 3 + 1 uncharted index entry). Privacy register `open` stayed unchanged at **264** while undated post-1920 mentions tightened from `unplaceable` to `inferred-restricted` (`139 → 708`).
- Models and costs: no model API calls; done in a coding-assistant session.
- Lesson: [identifying the same person across pages](lessons/2026-12-08-185000-identifying-people-across-pages.md).

### 8 December: verifying kinship across the whole book

- Extended the append-only ledger (`database/appearance_decisions.py`) with `relationship` (confirming or adding verified links with `original_label`, rule provenance `inference_rule_id`/`version`/`evidence_ref`, and optional unnamed `new_person` + `dossiers.jsonl.gz` refresh) and `reject_relationship` (marking wrong proposals `rejected` without deleting rows; 0 new tables, 0 new columns), enforcing zero dropped/merged endpoints, zero self-parenting across `same_person` components, and zero parent cycles. Updated `publish/privacy_register.py` to skip `rejected` relationships and added `check_kinship()` to `database/verify_edition.py`.
- Replaced noisy page-scoped model proposals (**713 of 1,581 = 45%** rejected: 377 broken index links, 135 merged-endpoint, 55 dropped-endpoint, 31 inverted `父 → wife`, 27 p. 30 inverted `child`, 57 duplicate rows, 29 wrong chart assignments, 3 parent-on-husband, 1 inverted `生父`) using scan-measured horizontal rules (`chart-row-measurements.json`), generation-band alignment (including a mid-spread generation transition on spread 17), right-to-left column tracking, preceding-column checks separating 15 wrapped `日 | 生父…` wife columns from 8 true adoption `生父` notes, and Step 6's `same_person` links.
- Auto-applied **2,331** exact `editor_rule` decisions (`1,647` verified same-page links + `684` garbage rejections) and presented all **459** remaining proposals — including 2 retroactive Step 5/6 catches (an index father–son fuse caught by the DAG self-loop guard and a wrapped university-enrollment continuation), 8 geometry-vs-model overrides (+ 29 wrong model rejections), 27 single-row traditional `女 + husband` splits into unnamed Lee daughter + named husband (+ 6 unlinked `夫` husbands), 255 cross-page parent continuations, 68 wrapped wives, 17 wrapped in-law fathers, and 14 adoption `生父` links — plus **20** random spot-checks on one consolidated HTML review page with side-by-side crops. The maintainer approved all proposals.
- **Step 7 complete:** **1,450 active `parent` links** (100% reviewed and labeled: `806` `子`, `327` `女`, `317` `父`) + **617 active `spouse` links** (100% reviewed), connecting **1,116 distinct descendants** in one unbroken 32-generation tree from the 1st-generation founder (`0` cycles, `0` self-loops, `0` orphans, `0` dropped/merged endpoints; **2,072 distinct real people**; privacy register unchanged at **264 `open`**).
- Models and costs: no model API calls; done in a coding-assistant session.
- Lesson: [verifying kinship from chart geometry instead of model guesses](lessons/2026-12-08-200500-verifying-kinship-from-chart-geometry.md).

### 8 December: normalizing historical dates

- Extended `database/claim_dates.py` (supporting optional `陽`/`陰` before `月`, deterministic Joseon `reign + ganji` resolution with automatic `uncertain` marking on contradictory pairs, and explicit Gregorian day bounds), added `database/normalize_dates.py` (`0` new tables, `0` new columns; preserves `original_text` and `date_as_written` verbatim and rebuilds `birth_year_claims` over `fact_kind = 'birth'` on `real` people), added the 9th ledger decision type `date_override` (plus `reject_relationship` retraction via `supersedes`) to `database/appearance_decisions.py`, and added `check_dates()` to `database/verify_edition.py`.
- Audited all 46 `check_date()`/chronology flags plus 24 undated truncated/edge rows against 180-DPI scans, dry-simulated post-override `>1` birth-year and parent–child age-gap checks, and delivered all **58** proposed ledger decisions (46 layout/wrap/kind/split-prefix fixes, 8 unambiguous 1989 typesetter year slips, 3 printed 60-year cycle slips, and 1 retracted Step 7 adoption-note link) plus the scan-verified 1989 `己`/`乙` and `cycle-mismatch` catalog and **20** stratified random spot-checks on one consolidated HTML review page. The maintainer approved all proposals.
- **Step 8 complete:** **2,023** birth/death-family facts normalized (`1,540` real date facts with `recorded_date`: `1,365` day, `18` month, `157` year; `sub_1000_recorded_years = 0`; `16` Gregorian, `310` lunisolar, `1,488` unmarked 1896–1989; `1,333` rows in `birth_year_claims`; working privacy register fail-closed at `253` open with `0` newly opened).
- Models and costs: no model API calls; done in a coding-assistant session.
- Lesson: [normalizing historical dates, separating layout splits from source-book typos](lessons/2026-12-08-205000-normalizing-historical-dates.md).

### 8 December: normalizing places and resolving burial dittos

- Built a 258-node Korean and international administrative hierarchy (`database/reference/places.json`) and snapshot-guarded `database/normalize_places.py` (`0` new tables, `0` new columns; added `check_places()` to `database/verify_edition.py`).
- Linked **670 of 722** real place-bearing facts (`292` burials, `232` clan seats, `145` residences, `1` birth place), including **24 of 27** burial dittos (`墓右同`, `右同`, `墓上同`, `墓同上丁坐`, `墓同原`, `墓乾位雙墳`) resolved across `same_person` components with `place_match_source_passage_id` provenance, and fixed **9** misclassified `residence` rows (`8` `大在`/`서울大在` → `education`, `1` `禁養山` → `burial`) via the append-only ledger after maintainer review ("accept all").
- Models and costs: no model API calls; done in a coding-assistant session.
- Lesson: [normalizing places, resolving burial dittos, and catching non-place codes](lessons/2026-12-08-224000-normalizing-places-and-burial-dittos.md).

## Coverage of the 64 documented mistakes

Every mistake and challenge documented in the project's records maps to one lesson. Some lessons cover several items that share a cause.

| # | Mistake or challenge | Lesson |
|---:|---|---|
| 1 | A p. 16 crop was misplaced by one grid row; both independent readers read the adjacent row; 34 entries moved down 63 px | [Misplaced crops](lessons/2026-11-27-131401-misplaced-crops-mislead-every-reader.md) |
| 2 | Fallback font order reversed in the 23 November final-pass build (32 characters, 383 occurrences) | [Fonts](lessons/2026-11-27-131402-font-order-and-font-embedding.md) |
| 3 | The notes assembly embedded the whole Arial Unicode font; subsetting cut the PDF from 23.6 MB to 8.4 MB | [Fonts](lessons/2026-11-27-131402-font-order-and-font-embedding.md) |
| 4 | OpenAI `gpt-5-mini` returned insufficient credits; switched to in-session vision, then OpenRouter | [Provider failures](lessons/2026-11-27-131403-provider-failures-and-fallbacks.md) |
| 5 | Exact-substring validation passed with zero errors while courtesy names, index names and Hanja/Hangul pairs were counted as separate people | [Source-matched text](lessons/2026-11-27-131404-source-matched-text-is-not-a-person.md) |
| 6 | Qwen3-VL returned zero people on an opening with visible names | [Whole-page passes](lessons/2026-11-27-131405-whole-page-passes-miss-silently.md) |
| 7 | Multi-image prompts returned valid characters under the wrong crop IDs | [Multi-image prompts](lessons/2026-11-27-131406-multi-image-prompts-swap-crop-ids.md) |
| 8 | Full-page Flash-Lite missed all six planted characters; a Qwen full-page pass missed heading corrections | [Whole-page passes](lessons/2026-11-27-131405-whole-page-passes-miss-silently.md) |
| 9 | Sixteen page-audit responses timed out or failed to parse; recovered with Gemini 2.5 Flash | [Provider failures](lessons/2026-11-27-131403-provider-failures-and-fallbacks.md) |
| 10 | Cell readers dropped strokes in 一/二/三 references; 51 references rechecked, 5 more errors found later | [Small strokes](lessons/2026-11-27-131407-small-strokes-circles-and-digits-drop-out.md) |
| 11 | Missing 一 in generation labels on pp. 18 and 20, missed by an earlier screen | [Small strokes](lessons/2026-11-27-131407-small-strokes-circles-and-digits-drop-out.md) |
| 12 | A region rectangle cut through 下, so the model kept reading 見 | [Misplaced crops](lessons/2026-11-27-131401-misplaced-crops-mislead-every-reader.md) |
| 13 | Models dropped zero circles and digits; 상묵 was read as 상무 | [Small strokes](lessons/2026-11-27-131407-small-strokes-circles-and-digits-drop-out.md) |
| 14 | 鎭/鎮 inconsistency (145 vs 36, both forms on one page) led to an editorial rule | [Variant and circle rules](lessons/2026-11-27-131408-variant-and-circle-rules.md) |
| 15 | The circle convention was contradicted by at least 12 locked occurrences | [Variant and circle rules](lessons/2026-11-27-131408-variant-and-circle-rules.md) |
| 16 | Model explanations invented component analyses for disputed glyphs | [Invented explanations](lessons/2026-11-27-131409-models-invent-explanations.md) |
| 17 | The PDF's double text layer made extraction return a character twice | [PDF text layers](lessons/2026-11-27-131410-pdf-double-text-layer.md) |
| 18 | A date drawn across a heading on p. 86 and an incomplete border on p. 114, found only by whole-book proofing | [Whole-book proofing](lessons/2026-11-27-131411-whole-book-proofing-and-duplicate-runs.md) |
| 19 | The renderer's measuring window caught neighboring ink; crowded pairs needed repeated fixes | [Renderer window](lessons/2026-11-27-131412-renderer-measuring-window.md) |
| 20 | Duplicate runs left an extra 且 and a stray 一 in the render | [Whole-book proofing](lessons/2026-11-27-131411-whole-book-proofing-and-duplicate-runs.md) |
| 21 | The first grouping trial crashed; 27 pages were skipped for poor line detection | [Grouping trial](lessons/2026-11-27-131413-grouping-trial-crash-and-skipped-pages.md) |
| 22 | The reference set itself had two errors, found by evaluating against it | [Testing the reference](lessons/2026-11-27-131415-testing-the-reference-and-the-evaluator.md) |
| 23 | An independent review found the evaluator discarded offsets, ignored run order and mis-scored continuations | [Testing the reference](lessons/2026-11-27-131415-testing-the-reference-and-the-evaluator.md) |
| 24 | A code-review skill run failed because its scope included unrelated unstaged files | [Code review scope](lessons/2026-11-27-131416-code-review-scope.md) |
| 25 | Page extraction: 17 quote alignment failures, 7 facts crossing entry boundaries, a label defect, 2 of 10 parent choices wrong on a sample page | [Source-matched text](lessons/2026-11-27-131404-source-matched-text-is-not-a-person.md) |
| 26 | A second reader reused a local person ID with a different cited run | [Person ID scope](lessons/2026-11-27-131417-reader-person-id-scope.md) |
| 27 | A test confused a chronological page number with a printed page number | [Two page numbers](lessons/2026-11-27-131414-two-page-numbering-systems.md) |
| 28 | A stage ran without `ce-compound` or timings and was reconstructed afterwards | [What was never recorded](lessons/2026-11-27-131418-what-was-never-recorded.md) |
| 29 | The Tesseract command, version and thresholds were never recorded | [What was never recorded](lessons/2026-11-27-131418-what-was-never-recorded.md) |
| 30 | The coding assistant's model, version, tokens and cost were not captured in several stages | [What was never recorded](lessons/2026-11-27-131418-what-was-never-recorded.md) |
| 31 | An archive catalog image was only a 100 × 150 thumbnail | [Archive thumbnails](lessons/2026-11-27-131419-archive-thumbnails.md) |
| 32 | Text-to-speech mispronounced a place name; a transcribe-back check with retries was added | [Text-to-speech](lessons/2026-11-27-131420-text-to-speech-pronunciation.md) |
| 33 | The video pipeline was hard-wired to `/tmp` paths and copy-pasted retry scripts | [Video pipeline paths](lessons/2026-11-27-131421-video-pipeline-hard-coded-paths.md) |
| 34 | Checks against the physical book settled scan ambiguities that no model could | [The physical book](lessons/2026-11-27-131422-the-physical-book-settles-what-scans-cannot.md) |
| 35 | A 14-hour, 60-opening session had no instrumented time breakdown | [What was never recorded](lessons/2026-11-27-131418-what-was-never-recorded.md) |
| 36 | Nine dates had three-digit years: the 一 was lost at column and page breaks or skipped by the reader; some were also stored as births or on the wrong appearance | [Leading 一](lessons/2026-11-28-221257-years-lose-their-leading-one.md) |
| 37 | The readers labeled 4,732 facts with 158 different strings; an entry's own birth alone had 15 | [A label is not a kind](lessons/2026-12-07-195057-a-label-is-not-a-kind.md) |
| 38 | One label covered several kinds: a wife's father under a child-marker label, clan seats under `place`, 大卒 stored as a death, index page numbers stored as births | [A label is not a kind](lessons/2026-12-07-195057-a-label-is-not-a-kind.md) |
| 39 | Facts about a wife or her father were stored on another person, and the first kind list worked around it by putting "whose" into the kind | [A label is not a kind](lessons/2026-12-07-195057-a-label-is-not-a-kind.md) |
| 40 | Index headings, branch names, page numbers (104 records) and margin generation labels (5 records on pp. 17–26) were extracted as people; 40 `age` facts and 30 index "births" were page numbers | [Reviewing appearances](lessons/2026-12-08-133500-reviewing-appearances-against-the-scan.md) |
| 41 | Same printed name split into up to four records, while daughters printed as 女 + husband's name legitimately share text with the husband and are not duplicates | [Reviewing appearances](lessons/2026-12-08-133500-reviewing-appearances-against-the-scan.md) |
| 42 | Truncated or title-bearing names sat on shared passages that could not be edited in place without corrupting other records | [Reviewing appearances](lessons/2026-12-08-133500-reviewing-appearances-against-the-scan.md) |
| 43 | A transcription typo (西 for 酉 on p. 25) and a Hangul vowel misreading (p. 34) survived whole-book proofing; pilot and batch 2 spot-checks were accepted in chat without opening the review page | [Reviewing appearances](lessons/2026-12-08-133500-reviewing-appearances-against-the-scan.md) |
| 44 | Cross-page and column-wrap continuations spawned 12 `unnamed` placeholder records; four fake `parent` records were sliced from wives' own surnames (`<surname>氏`); a daughter's `女` marker and Hangul name were split into two spouse-linked records | [Reviewing appearances](lessons/2026-12-08-133500-reviewing-appearances-against-the-scan.md) |
| 45 | Source-book typesetter omission of `父` before a wife's father (verified by column pitch and period naming convention); stem heuristic missed 12 non-adjacent/numeral absorbed date characters and the wife title `恭人` | [Reviewing appearances](lessons/2026-12-08-133500-reviewing-appearances-against-the-scan.md) |
| 46 | Ledger `name_span` validation rejected re-applying an already-applied fix carrying `from_text`; a father-in-law had been falsely opened in the privacy register by his daughter's 1912 birth date | [Reviewing appearances](lessons/2026-12-08-133500-reviewing-appearances-against-the-scan.md) |
| 47 | Empty-form `chart_subject` rows slipped past an `unnamed`-only scanner, hiding 8 retroactive batch 2 rows, 63 margin labels, and a p. 74 mega-dump record holding 16 facts and 15 links; global SQL audit caught 1 missed batch 2 father-in-law holding a wife's 1868 death and burial | [Reviewing appearances](lessons/2026-12-08-133500-reviewing-appearances-against-the-scan.md) |
| 48 | Branch-section naming shift starting at p. 69 (121 modern wives printed with `氏` + given name vs. 0 on pp. 17–68); physical-book typesetter date slip (`一十一八年`) and 5 more surviving layout/transcription typos across pp. 1–134 | [Reviewing appearances](lessons/2026-12-08-133500-reviewing-appearances-against-the-scan.md) |
| 49 | Burial ditto `父同`, fake-parent and clan-seat slices, `alternate_name`-only row, and 8 non-chart non-people (photo caption, preface heading, 6 prose collective nouns) extracted as people; 2 genuinely ambiguous cases quarantined onto one consolidated review page and settled via named `new_person` + `dossiers.jsonl.gz` refresh | [Reviewing appearances](lessons/2026-12-08-133500-reviewing-appearances-against-the-scan.md) |
| 50 | 79 of 214 printed `見上`/`見下` chart cross-reference runs were missing from `facts(fact_kind='page_reference')`, plus 4 non-exact pairs (courtesy name stored, `ko`-tagged Hangul/Hanja, printed-book Hanja mismatch, and off-by-1 page pointer) | [Identifying across pages](lessons/2026-12-08-185000-identifying-people-across-pages.md) |
| 51 | Global Hanja name matching on the `早見表` index would silently merge homonyms across branches; `(x, y)` column geometry prevented homonym traps, exposed 38 leftover Step 5 index bugs (3 non-people + 35 same-run duplicates), and surfaced 3 index layout typos + 17 printed-book index-vs-chart spelling variants | [Identifying across pages](lessons/2026-12-08-185000-identifying-people-across-pages.md) |
| 52 | ~82 unreferenced repeated chart names are distinct homonyms (including two men sharing name and birth year, born 11 days apart) vs. 12 proven adoption pairs; front/back-matter homonyms required `早見表`'s `現住所` residence band to disambiguate | [Identifying across pages](lessons/2026-12-08-185000-identifying-people-across-pages.md) |
| 53 | Per-person queries against the unindexed `dossier_entries` view stalled on 3,000-row loops; dry-running `appearance_decisions.check()` before HTML generation caught a Hangul-only `model-*` ID mismatch before review | [Identifying across pages](lessons/2026-12-08-185000-identifying-people-across-pages.md) |
| 54 | Page-scoped vision/LLM extraction failed on 45% of kinship links (713 of 1,581 rejected: 377 index dumps, 27 inverted `child` dumps, 31 inverted `父→wife`, 190 dropped/merged endpoints, 29 wrong chart assignments) while missing 279 `女` daughters, 253 `子` sons, ~130 wives, and 975 of 977 `子`/`女` labels | [Verifying kinship](lessons/2026-12-08-200500-verifying-kinship-from-chart-geometry.md) |
| 55 | Four physical chart-grid traps broke naive geometry: a mid-spread generation-band transition on spread 17 (`20→25`), 6+ page blank upper-row spans, children wrapping to the right of a new `見上` head under blank whitespace, and 15 wrapped `日 \| 生父…` wife birth-date columns mimicking adoption `生父` notes | [Verifying kinship](lessons/2026-12-08-200500-verifying-kinship-from-chart-geometry.md) |
| 56 | Role inversion on traditional `女 + husband` pairs (`candidate-*` holds the husband with leftover marker `女`, unnamed `model-*` holds the Lee daughter) plus 27 single-row `女 + husband` entries needing unnamed daughter splits so parent links sit on the daughter, not the husband | [Verifying kinship](lessons/2026-12-08-200500-verifying-kinship-from-chart-geometry.md) |
| 57 | Distinct-person DAG self-loop guard caught an accidental Step 6 father–son merge on p. 16; role audit caught a wrapped university-enrollment continuation; `publish/privacy_register.py` updated to ignore `review_status = 'rejected'` links | [Verifying kinship](lessons/2026-12-08-200500-verifying-kinship-from-chart-geometry.md) |
| 58 | `check_date()` skipped truncated years without `年`, a `月`-for-`年` typo, a misclassified `見上` cross-reference, and 7 cross-page date wraps (including wrapped husband facts attached to wives); `陽` between `年` and `月` dropped month/day on 12 solar dates | [Normalizing dates](lessons/2026-12-08-205000-normalizing-historical-dates.md) |
| 59 | Split `reign + ganji` prefix rows injected conflicting second birth years on 2 people; post-override chronology checks caught a duplicate un-overridden typo row and a Step 7 adoption-note parent link | [Normalizing dates](lessons/2026-12-08-205000-normalizing-historical-dates.md) |
| 60 | Systematic 1989 printed-book `己`/`乙` confusion caused 8 `cycle-mismatch` dates and all 4 unresolvable Joseon `reign + ganji` dates, alongside 6 unambiguous typesetter year slips and printed 60-year cycle / chronology inversions | [Normalizing dates](lessons/2026-12-08-205000-normalizing-historical-dates.md) |
| 61 | Resolving `recorded_date` on split bare `reign + ganji` rows triggered `publish/privacy_register.py`'s fail-closed `partial: True` guard on 11 pre-1920 records (`264 → 253` open, 0 newly opened) | [Normalizing dates](lessons/2026-12-08-205000-normalizing-historical-dates.md) |
| 62 | Colliding Korean myeon/ri names across neighboring counties (`聖壽面`, `花山里`, `南陽`) require parent-qualified aliases and depth-first matching | [Normalizing places](lessons/2026-12-08-224000-normalizing-places-and-burial-dittos.md) |
| 63 | Burial dittos (`墓右同`, `墓上同`, `墓同原`) require `same_person` expansion to find the relative's burial across appearances and `place_match_source_passage_id` to preserve provenance | [Normalizing places](lessons/2026-12-08-224000-normalizing-places-and-burial-dittos.md) |
| 64 | Eight university-enrollment abbreviations (`大在`/`서울大在`) and one protected grave-mountain note (`禁養山`) were misclassified under `residence`, alongside scan-verified place OCR/print slips (`서울상제`, `澤陽`, `大阪村茨市`) | [Normalizing places](lessons/2026-12-08-224000-normalizing-places-and-burial-dittos.md) |
| — | Publishing stage: leak risks found while planning this repository | [Publishing without leaking](lessons/2026-11-27-131423-publishing-without-leaking.md) |

## All lessons

1. [A misplaced crop makes every reader wrong in the same way](lessons/2026-11-27-131401-misplaced-crops-mislead-every-reader.md) (items 1, 12)
2. [Font order and font embedding in the final build](lessons/2026-11-27-131402-font-order-and-font-embedding.md) (items 2, 3)
3. [Provider failures: credits, timeouts and rate limits](lessons/2026-11-27-131403-provider-failures-and-fallbacks.md) (items 4, 9)
4. [Text that matches the source can still mean the wrong thing](lessons/2026-11-27-131404-source-matched-text-is-not-a-person.md) (items 5, 25)
5. [A whole-page pass can return nothing, or miss what you planted](lessons/2026-11-27-131405-whole-page-passes-miss-silently.md) (items 6, 8)
6. [Multi-image prompts put right answers under wrong IDs](lessons/2026-11-27-131406-multi-image-prompts-swap-crop-ids.md) (item 7)
7. [Small strokes, circles and digits drop out](lessons/2026-11-27-131407-small-strokes-circles-and-digits-drop-out.md) (items 10, 11, 13)
8. [One printed character, two typed forms: the 鎭 and circle rules](lessons/2026-11-27-131408-variant-and-circle-rules.md) (items 14, 15)
9. [Model explanations can be invented](lessons/2026-11-27-131409-models-invent-explanations.md) (item 16)
10. [A PDF with two text layers returns characters twice](lessons/2026-11-27-131410-pdf-double-text-layer.md) (item 17)
11. [Defects that only a whole-book comparison finds](lessons/2026-11-27-131411-whole-book-proofing-and-duplicate-runs.md) (items 18, 20)
12. [The renderer measured its neighbor's ink](lessons/2026-11-27-131412-renderer-measuring-window.md) (item 19)
13. [The first grouping trial crashed, then skipped 27 pages](lessons/2026-11-27-131413-grouping-trial-crash-and-skipped-pages.md) (item 21)
14. [A chronological page number is not a printed page number](lessons/2026-11-27-131414-two-page-numbering-systems.md) (item 27)
15. [Testing the reference set and the evaluator](lessons/2026-11-27-131415-testing-the-reference-and-the-evaluator.md) (items 22, 23)
16. [An automated code review failed because its scope was too wide](lessons/2026-11-27-131416-code-review-scope.md) (item 24)
17. [A second reader reused a person ID for a different place](lessons/2026-11-27-131417-reader-person-id-scope.md) (item 26)
18. [What was never recorded](lessons/2026-11-27-131418-what-was-never-recorded.md) (items 28, 29, 30, 35)
19. [An archive catalog image was only a thumbnail](lessons/2026-11-27-131419-archive-thumbnails.md) (item 31)
20. [Text-to-speech mispronounced a place name](lessons/2026-11-27-131420-text-to-speech-pronunciation.md) (item 32)
21. [The video pipeline was tied to one machine](lessons/2026-11-27-131421-video-pipeline-hard-coded-paths.md) (item 33)
22. [The physical book settled what no scan or model could](lessons/2026-11-27-131422-the-physical-book-settles-what-scans-cannot.md) (item 34)
23. [Publishing the methods without publishing the family](lessons/2026-11-27-131423-publishing-without-leaking.md) (publishing stage)
24. [Years lose their leading 一](lessons/2026-11-28-221257-years-lose-their-leading-one.md) (item 36)
25. [A model's label is not a kind](lessons/2026-12-07-195057-a-label-is-not-a-kind.md) (items 37, 38, 39)
26. [Reviewing person appearances against the scan](lessons/2026-12-08-133500-reviewing-appearances-against-the-scan.md) (items 40–49)
27. [Identifying the same person across pages](lessons/2026-12-08-185000-identifying-people-across-pages.md) (items 50–53)
28. [Verifying kinship from chart geometry instead of model guesses](lessons/2026-12-08-200500-verifying-kinship-from-chart-geometry.md) (items 54–57)
29. [Normalizing historical dates, separating layout splits from source-book typos](lessons/2026-12-08-205000-normalizing-historical-dates.md) (items 58–61)
30. [Normalizing places, resolving burial dittos, and catching non-place codes](lessons/2026-12-08-224000-normalizing-places-and-burial-dittos.md) (items 62–64)
31. [Cleaning, romanizing, translating, and inferring book-intended genealogy without column bloat](lessons/2026-12-09-205500-cleaning-romanizing-translating-and-inferring.md) (items 65–68)
