# Cleaning, romanizing, translating, and inferring book-intended genealogy without column bloat

Appendix items: 65, 66, 67, 68. Date: 9 December 2026 (JST).

Terms used here:

- **Three-way Korean romanization** stores `ko-Latn` renderings under an explicit `romanization_method` (`trusted_source`, `mccune_reischauer`, or `revised_2000`), keeping the original Hanja (`ko-Hani`) unspaced and starting word spacing at Hangul (`ko-Hang`) so both romanization standards inherit clean word boundaries.
- **Book-intended deterministic inferences** are facts a Korean *jokbo* deliberately omits because the chart layout and clan rules make them unambiguous: generation (`世`), branch generation (`派世`), inherited agnatic surname and clan seat (`本貫`), wife and father-in-law natal clan seats, prescribed generation character (`行列字`), branch membership (`派`), sole-wife mother links, chart-tier sibling birth order, shared burial grounds (`合窆`, `合祔`), and vital status at publication.

## Summary

After Step 12 (Places), four sequential passes prepared the working edition (`2,971` real person appearances across `2,077` distinct individuals) for the Step 11 authenticity audit and Step 10 English publication:
1. **Edition cleanup and integer primary keys** (`clean_edition.py` + `migrate_int_pks.py`): rescued stranded facts on merged rows, compacted duplicates, derived zero-conflict `sex` for 100% of people (`1,279` male, `798` female), standardized every table to `INTEGER` primary keys with `slug TEXT UNIQUE`, and created the `distinct_people` view.
2. **Multilingual `text_renderings`, word tokenizer, and Tier 1 English translations** (`populate_text_renderings.py` + `populate_en_translations.py`): populated `69,218` renderings across places, facts, and passages — keeping `ko-Hani` verbatim, persisting Hangul word spacing that flows into McCune-Reischauer and 2000 Revised `ko-Latn`, and translating 100% of Tier 1 free-text and semi-structured facts (`755` facts across `13` kinds + `15` title passages = `555` unique strings, split into neutral `en` vs. MR/2000-Revised `en` where proper nouns differ).
3. **Step 13 Stage 1 (pre-inference anomaly cleanup)** (`audit_step13_anomalies.py` + `apply_post_clean_decisions.py`): audited and resolved the small set of genuine graph, name, and DOB errors *before* running deterministic inferences (`1` generation-cycle edge retracted, `1` duplicate office-as-name dropped, `3` wrapped/split death-as-birth date anomalies fixed, `4` intentional book/testimony anomalies marked `preserve_printed_anomaly`).
4. **Step 13 Stage 2 (deterministic genealogical inferences, 0 new tables, 0 new columns on `people`)** (`infer_genealogy.py` + upgraded `normalize_places.py`): populated `15,235` inferred `facts`, `1,919` `inferred_full_name` entries, `998` unambiguous sole-wife mother links, and `684` `sibling` links into existing tables, projected typed `generation`, `branch_generation`, `branch`, and `vital_status_1988` through `distinct_people`, and added `verify_edition.py::check_inferences()`.

**Item 65 (do not use `氏` as a female-sex heuristic; derive sex structurally).** Surname-only husbands appear in traditional entries as `夫[Surname]氏`, so matching `%氏%` misclassifies male spouses. Deriving sex purely from structural kinship markers (`子`, `女`, `配`, `夫`, father-in-law `父`) across `same_person` components yielded `0` conflicts across all `2,077` distinct individuals.

**Item 66 (post-clean INTEGER-PK databases with `text_renderings` need explicit FK-safe delete order).** Because `text_renderings` carries `fact_id` foreign keys plus self-referencing `derived_from_rendering_id` (and `name_forms` carries `derived_from_name_form_id`) without `ON DELETE CASCADE`, any post-clean drop or delete-and-reinsert idempotency pass must clear self-FKs and delete children before parents (`text_renderings` -> `name_forms` -> `names` -> `facts` -> `relationships` -> `people`).

**Item 67 (scope chart-tier `birth_order` strictly to agnatic, non-adoptive fathers).** Two domain traps surfaced immediately when testing sibling birth order: (a) including non-agnatic fathers (`父`, wives' fathers) falsely assigns `daughter:1` to married-in wives whose natal siblings are not charted; and (b) including adoptive `parent` edges places an adopted son under two fathers, colliding on slugs and misstating birth order. Filtering to agnatic fathers and non-adoptive `parent` edges eliminated both traps, while skipping and logging `24` sibling groups whose chart order contradicts recorded birth years.

**Item 68 (avoid column bloat on `people`; check privacy-register `class` invariance rather than byte equality).** Storing all 10 inferred attributes in existing `facts`, `names`/`name_forms`, and `relationships` tables keeps per-claim provenance intact and lets conflicting readings coexist, while extending the `distinct_people` SQL view with `GLOB '[0-9]*'` integer casts provides one-line `GROUP BY generation` queries with `0` new columns on `people`. Adding sole-wife mother and sibling links legitimately refines `16` `unplaceable` restricted appearances to `inferred-restricted` (still restricted), so Stage 2 privacy verification asserts **0 `open` ↔ `restricted` `class` flips** across all `2,971` appearances.

## Impact

- **Zero-schema-bloat Step 13 (`validation-2026-12-09-step13.json`):** `0` new tables, `0` new columns on `people`, `0` tree-vs-printed generation mismatches, `0` parent cycles/self-loops, `0` intra-component conflicts, and exact `0`-row-delta idempotency on re-run.
- **Privacy & tests:** Stage 2 privacy-register diff recorded **0** `open`/`restricted` `class` flips; **280 / 280** unit tests pass (`144` `database`, `130` `publish`, `6` `pilot/hojok-prototype`).

## Lesson

Clean genuine graph and date defects *before* running deterministic genealogical inferences so errors do not multiply across generations, surnames, and sibling orders. Store inferred attributes in existing tables with explicit provenance and project typed convenience columns through a SQL view instead of bloating the core `people` table. Always enforce FK-safe deletion order across self-referencing rendering/name tables, scope sibling birth order to agnatic non-adoptive fathers, and verify kinship inferences against fail-closed privacy `class` invariance.

## Evidence

- Run records (internal): `database/runs/2026-12-09-edition-cleanup-and-dedup.md`, `database/runs/2026-12-09-en-translations.md`, `database/runs/2026-12-09-step13-deterministic-inferences.md`.
- Plan & learning (internal): `docs/plans/2026-12-09-1830-feat-step13-deterministic-inferences-plan.md`, `docs/solutions/workflow-issues/post-clean-fk-safe-ledger-and-deterministic-genealogical-inference.md`.
