# Normalizing historical dates, separating layout splits from source-book typos

Appendix items: 58, 59, 60, 61. Date: 8 December 2026 (JST).

Terms used here:

- A **Joseon reign + ganji date** names a monarch's temple title (such as `肅廟`, `英廟`, `正廟`, `純廟`, `憲廟`, `哲廟`, `高廟`) followed by a 60-year sexagenary cycle pair (such as `丙申` or `丁巳`). Because no Joseon reign exceeded 52 years, every valid `(reign, ganji)` pair resolves deterministically to a single calendar year.
- A **source-faithful calendar policy** records only what the printed book justifies: explicit solar (`陽`) dates become `gregorian` with exact day bounds; explicit lunar/leap (`陰`/`閏`) dates become `lunisolar` (`explicit`); pre-1896 dates (before Korea adopted the solar calendar on 1 January 1896) become `lunisolar` (`historical_context`); and unmarked 1896–1989 dates stay `unknown` rather than guessing solar vs. lunar.
- A **`date_override` ledger decision** (`database/appearance_decisions.py`) updates structured date columns on a scan-verified anomaly while keeping `facts.original_text` and `facts.date_as_written` immutable.

## Summary

Step 8 deterministically normalized structured date columns across all **2,023** birth/death-family `facts` rows (plus **1** `family_supplied` record) in the 1989 volume using `database/normalize_dates.py` and `database/appearance_decisions.py` (`0` new tables, `0` new columns), bringing real dated facts to **1,540** (`1,365` day-precision, `18` month-precision, `157` year-precision), reducing sub-1000 truncated years from **7 → 0**, and rebuilding `birth_year_claims` over `fact_kind = 'birth'` on `real` people (**1,333** rows). Auditing both `check_date()` flags and all undated rows against 180-DPI scans — and then checking parent–child age gaps across Step 7's 32-generation tree — uncovered four distinct failure modes that a regex-only normalizer would miss.

**Item 58 (`check_date()` misses truncated years without `年`, cross-page wraps, and misclassified event kinds).** Because `claim_dates.check_date()` validates strings containing `年`, it skipped truncated prefixes cut off before `年` (`庚申一九`, `丙辰一八五`, `己酉一九〇`, `丙辰一九七六`, `丁丑一八一七`), a `月`-for-`年` print typo (`一九三六月`), a cross-reference (`見上…`) misclassified as `birth`, and **7** cross-page date wraps — including two page boundaries where a husband's wrapped birth, death, and burial columns on the next page's right edge had been attached to his wife's record. Sweeping every `recorded_date IS NULL` birth/death row that was neither a clean bare ganji nor a clean month-day phrase caught all of them. Separately, extending the month regex to allow an optional `陽`/`陰` marker between `年` and `月` recovered month and day on all **12** full-date explicit solar (`陽`) entries.

**Item 59 (split reign-prefix duplicates and post-override chronology checks).** When page extraction split a single printed birth clause into two rows — one holding only the `reign + ganji` prefix and the other holding the 4-digit year — resolving `reign + ganji` silently injected a second, conflicting birth year on the same person whenever the printed ganji disagreed with the 4-digit year. Querying for `>1` distinct birth year per person and checking parent–child age gaps (`<12` or `>75` years) across the 32-generation tree immediately surfaced both split-prefix conflicts, a second duplicate birth row that still carried an un-overridden year typo, and one leftover Step 7 geometry link that had attached an adoption-note mention under a younger brother (retracted cleanly via `reject_relationship` + `supersedes`).

**Item 60 (systematic 1989 printed-book `己`/`乙` confusion and unambiguous typesetter slips).** Direct 180-DPI scan inspection proved that **12** date contradictions across the book — 8 `cycle-mismatch` dates with 4-digit years and **all 4** unresolvable Joseon `reign + ganji` dates (`高廟乙卯` ×2, `憲廟乙酉`, `正廟乙酉`, where the matching `己` year falls squarely inside each king's reign) — are literally printed in the 1989 book rather than OCR errors. Six further physical-book typesetter slips (`一八八〇` for an 1800 death on a 1732 birth, `一九三六月` for `一九三六年`, `一八六八` for a 1968 son of a 1937 father, `一十一八`, `一十七三`, and a wife entry cut off mid-year at `丙辰一九一` before a blank margin) were overridden with their unambiguous ganji + family-context years while keeping `original_text` verbatim and setting `source_date_certainty = 'uncertain'`. Printed 60-year cycle slips and literal printed parent–child inversions were preserved verbatim and flagged `uncertain` for downstream authenticity auditing.

**Item 61 (fail-closed privacy register behavior on reign-era dates).** `publish/privacy_register.py` intentionally treats any `birth` row carrying a 4-digit `recorded_date` without a 4-digit numeral in `original_text` as `partial: True` (usable only to restrict, never to open). When `normalize_dates.py` resolved `recorded_date` on split bare `reign + ganji` rows sitting beside full 4-digit birth rows on 11 pre-1920 ancestors, the working-edition dry privacy register shifted conservatively from `264 → 253` `open` (**0** people newly opened; `dated>1920` rose by `+2` as two post-1920 births were recovered from truncated/typo years).

## Impact

- **Structured date coverage (`validation-2026-12-08-step8.json`):** `1,540` real date facts with `recorded_date` (`1,365` day, `18` month, `157` year), `0` sub-1000 truncated years, `16` Gregorian (`15` explicit `陽` + `1` `family_supplied`), `310` lunisolar, `1,488` unmarked 1896–1989 (`unknown`), `1,768` `stated` and `46` `uncertain`; `birth_year_claims` rebuilt with `1,333` rows over `fact_kind = 'birth'` on `real` people.
- **Ledger & kinship integrity:** `58` editor-approved Step 8 ledger decisions (`7,383` active total; `1,449` active verified `parent` links with `0` cycles, `0` self-loops, `0` dropped/merged endpoints); **123 / 123** `database` and **130 / 130** `publish` tests pass.
- **Source-book error catalog:** All confirmed 1989 typesetter errors (`己`/`乙` confusions, year typos, 60-year cycle slips, and literal chronology inversions) are logged separately from OCR/layout defects for downstream endnotes and authenticity checks.

## How it was noticed

1. **Full-table undated sweep:** Beyond `claim_dates.check_date()`'s 42 flags, filtering all 1,867 real birth/death facts for `recorded_date IS NULL` (excluding clean bare ganji and clean month-day strings) exposed 24 additional truncated, wrapped, and misclassified rows.
2. **Dry-simulated post-override chronology audit:** Running `>1` distinct birth year per person and parent–child age-gap checks (`<12` or `>75`) on a temporary copy of the database after dry-applying overrides caught the two split reign-prefix conflicts, the duplicate un-overridden typo row, and the Step 7 adoption-note link before anything was written to the ledger.
3. **Consolidated HTML review:** All **58** proposed ledger decisions (grouped into layout/wrap fixes, 1989 typesetter slips, and 60-year/kinship flags) plus the verbatim `cycle-mismatch` catalog and **20** stratified random spot-checks (8 Joseon reign+ganji, 6 explicit `陽` solar, 6 standard 4-digit) were delivered on one HTML review page with 180-DPI scan crops and approved by the maintainer ("accept all").

## Root cause

- Column- and page-scoped extraction splits dates at arbitrary character boundaries, dropping `年` or trailing digits so year-regex validators never fire, and attaching right-edge wrapped continuations to the next person on the page.
- Typesetters working from handwritten or cursive manuscript genealogies systematically confuse visually similar stems (`己` vs. `乙`) and occasionally mis-set single digits or drop a trailing character at a margin.
- Recomputing `recorded_date` on split `reign + ganji` fragments interacts with both per-person birth-year aggregation and fail-closed privacy rules unless checked end-to-end.

## Fix

- **Parser & normalizer (`database/claim_dates.py`, `database/normalize_dates.py`):** Added optional `陽`/`陰` before `月`, deterministic Joseon `ERA_RANGES` resolution (automatically marking contradictory `era + ganji` pairs `recorded_date = NULL, source_date_certainty = 'uncertain'`), exact Gregorian day-bound calculation for explicit `陽` and `family_supplied` dates, snapshot-guarded column updates (`original_text` and `date_as_written` immutable), and `birth_year_claims` view rebuild over `fact_kind = 'birth'` on `real` people.
- **Ledger & verifier (`database/appearance_decisions.py`, `database/verify_edition.py`):** Added the 9th decision type `date_override`, allowed `reject_relationship` + `supersedes` to retract a superseded ledger link cleanly without editing history, and added `check_dates()` to `verify_edition.py`.

## Lesson

Do not stop date auditing at `check_date()` flags. Sweep every `recorded_date IS NULL` birth/death row for mid-year truncations, `月`-for-`年` slips, cross-page wraps, and misclassified non-date facts; then dry-simulate your overrides and run two whole-book invariants — `>1` distinct birth year per person and parent–child age gaps across the verified lineage DAG — before committing a single decision. Always inspect the scan before blaming OCR: in a 1989 typeset genealogy, recurring stem confusions (`己`/`乙`) and 60-year cycle slips often belong to the printed book itself and should be preserved verbatim with `certainty = 'uncertain'` rather than silently overwritten.

## Evidence

- The step 8 plan (`docs/plans/2026-12-08-202500-feat-step8-dates-plan.md`), run record (`database/runs/2026-12-08-step8-dates.md`), normalization and apply receipts (`normalize-dates-2026-12-08-203529.json`, `apply-appearance-decisions-2026-12-08-204541.json`, `normalize-dates-2026-12-08-204542.json`), verification receipt (`validation-2026-12-08-step8.json`), updated typesetting notes (`research/2026-12-08-typesetting-and-structure-notes.md`), and compounded learning (`docs/solutions/workflow-issues/historical-date-normalization-and-source-typos.md`), kept in the private repository.
