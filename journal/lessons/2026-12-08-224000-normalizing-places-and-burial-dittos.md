# Normalizing places, resolving burial dittos, and catching non-place codes

Appendix items: 62, 63, 64. Date: 8 December 2026 (JST).

Terms used here:

- **Administrative-unit granularity** normalizes every geographic mention to its most specific administrative unit (`country → province/metro → city/county [市/郡] → eup/myeon/gu [邑/面/區] → ri/dong [里/洞]`), while keeping micro-toponyms, mountain names, parcel numbers (`山九二番地`), and geomantic facing directions (`艮坐`, `壬坐`) verbatim in `facts.original_text`.
- A **burial ditto** (`墓右同`, `右同`, `墓上同`, `墓同上丁坐`, `墓同原`, `墓乾位雙墳`, `父同`) states that a wife or child is buried at the same site as their husband or father without repeating the place name.

## Summary

Step 12 populated the `places` table (`258` hierarchical administrative units, `0` new tables, `0` new columns) from a curated gazetteer (`database/reference/places.json`) and linked **`670` of `722`** real place-bearing facts (`292` burials, `232` clan seats, `145` residences, `1` birth place) via `database/normalize_places.py`. Auditing all `483` unique place strings against 180-DPI scans and Step 7's verified kinship graph surfaced three reusable lessons.

**Item 62 (colliding Korean administrative names require parent-qualified aliases and depth-first matching).** Several myeon and ri names recur in neighboring counties inside the same volume (`聖壽面` in both Imsil and Jinan; `花山里` in both Jangsu and Hamyang; `南陽里` in Jangsu vs. `南陽` in Hwaseong). Flat substring matching misassigns neighboring-county sites; qualifying colliding aliases with their parent unit and matching deepest hierarchy level first (then longest alias) resolved all direct links cleanly while noting historical renamings (such as `溪內面` → modern `長溪面`, `屯南面` → `烏樹面`, `己梅面` → `山東面`, `沃溝郡` → `群山市`, `裡里` → `益山市`).

**Item 63 (burial ditto resolution needs `same_person` expansion and `place_match_source_passage_id` provenance).** Resolving `24` of `27` burial dittos required expanding both the subject and the verified spouse/parent across Step 6's `same_person` components (because a husband's burial fact can sit on a different appearance row than the wife's entry), linking only when the relative's burials resolve to one unambiguous `place_id`, and storing the relative's burial passage in `facts.place_match_source_passage_id` so inherited places stay distinguishable from directly printed ones (`3` dittos stayed `NULL` where the husband himself had no named burial).

**Item 64 (non-place abbreviations and scan-verified OCR/print slips).** Auditing all unique `residence` and `burial` strings caught **8** university-enrollment abbreviations (`大在` / `서울大在`, short for `大學在學`, misclassified as `residence` → `education`) and **1** protected ancestral grave-mountain note (`禁養山`, `residence` → `burial`), plus scan-verified OCR/print slips (`서울상제 → 상계동`, `澤陽 → 潭陽`, `茂未郡富南面大小里 → 茂朱郡富南面大所里`, `聖嘉面 → 聖壽面`, `高丁 → 高亭里`, a column-truncated clan-seat prefix, `大阪村茨市 → 大阪府茨木市`, `冠岳森林 → 冠岳區新林洞`). Four genuinely ambiguous strings were kept `place_id = NULL` rather than guessing an unstated administrative unit.

## Impact

- **`places` table & links (`validation-2026-12-08-step12.json`):** `258` places (`0` parent cycles), `670` real place facts linked (`292` burial, `232` clan_seat, `145` residence, `1` birth_place), `24` burial dittos resolved with explicit provenance, `9` misclassified facts corrected via the append-only ledger (`s12-rev-001`–`009`).
- **Privacy & tests:** Working-edition privacy register unchanged (`253` open, `0` newly opened); **124 / 124** `database` and **130 / 130** `publish` tests pass.

## How it was noticed

1. Inspecting frequency tables of all `483` unique place texts immediately exposed `大在` (7 rows) and `서울大在` (1 row) inside `residence`, plus short/truncated burial strings.
2. Checking 180-DPI scan crops of 12 suspicious entries separated pure OCR slips (`서울상제`, `澤陽`) from literal 1989 print slips (`大阪村茨市`, `蟹山人`) and non-place phrases (`禁養山`, or a bare `墓` followed immediately by a father marker `父` + name).
3. Delivering all 9 proposed ledger fixes, all 27 burial dittos, top places, 4 kept-`NULL` ambiguous strings, and 20 stratified random spot-checks on one HTML review page allowed full verification in one pass ("accept all").

## Root cause

- Page-scoped extraction labels short 2-character codes in index/biography columns (`大在`) as `residence` without checking whether they abbreviate an education phrase.
- Korean administrative geography reuses identical myeon/ri names across adjacent counties and has undergone historical renamings between 1989 and today.
- Burial dittos rely on verified kinship + cross-page identity graphs that did not exist until Steps 6–7 were finished.

## Fix

- Added `database/reference/places.json` (`258` hierarchical places + parent-qualified aliases + explicit `non_places`/`ditto_markers`), `database/normalize_places.py` (snapshot-guarded applier ensuring `facts.original_text` never changes, plus `same_person`-aware ditto resolution with `place_match_source_passage_id` provenance), `database/test_normalize_places.py`, and `verify_edition.py::check_places()`.

## Lesson

Normalize places only after cross-page identities and kinship are verified, so burial dittos (`墓右同`, `墓上同`) can resolve cleanly across `same_person` components with auditable provenance. Match Korean administrative names depth-first with parent-qualified aliases for colliding counties, and always audit frequency lists of `residence`/`burial` for non-place abbreviations (`大在`) before trusting counts.

## Evidence

- The step 12 plan (`docs/plans/2026-12-08-211000-feat-step12-places-plan.md`), run record (`database/runs/2026-12-08-step12-places.md`), gazetteer (`database/reference/places.json`), normalization and apply receipts (`normalize-places-2026-12-08-223506.json`, `apply-appearance-decisions-2026-12-08-223714.json`, `normalize-places-2026-12-08-223716.json`), verification receipt (`validation-2026-12-08-step12.json`), and compounded learning (`docs/solutions/workflow-issues/korean-place-hierarchy-and-burial-ditto-resolution.md`), kept in the private repository.
