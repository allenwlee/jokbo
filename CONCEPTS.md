# Concepts

Shared domain vocabulary for this project — entities, named processes, and status concepts with project-specific meaning. Seeded with core domain vocabulary, then accretes as ce-compound and ce-compound-refresh process learnings; direct edits are fine. Glossary only, not a spec or catch-all.

### Jokbo
A family genealogy that records people and lineage relationships, often in a chart.

### Hojok
A historical household register used to record households for government administration.

### Hogu danja
A household declaration submitted for household registration.

### Junhogu
An official document certifying household register information.

### Person appearance
A reference to a possible person in a particular source passage, which may or may not identify the same individual as another appearance.

### Person candidate
An unreviewed proposed person appearance that still requires source-based assessment before it can be treated as an established identity.

### Restricted appearance
A person appearance that may only appear publicly as a short crop or reading, because its birth year is after 1920 or cannot be placed at 1920 or earlier. Its counterpart is an open appearance.

### Fact kind
The controlled category of a recorded fact about a person appearance, such as own birth, death, burial or office, chosen from a bounded list in book configuration. It sits beside the free-form label a reader originally gave the fact, which is kept unchanged. The kind comes from that label first; where one label was used for several kinds, a rule on the printed quote settles it (大卒 is education even under a death label).

### Working edition
A complete build of the database kept under the work directory for review and measurement. It carries its own receipt and verification result but does not replace the published edition until the project decides to release it.

### Published edition
The one packaged build of the database that readers and the public export rely on, with its fingerprints recorded beside it. It changes only through a deliberate release, never through a working rebuild.

### Appearance review ledger
An append-only JSON file of reviewed decisions (`appearance`, `merge`, `move_fact`, `fact_kind`, `name_span`, `identify`, `relationship`, `reject_relationship`) that classifies proposed person appearances as `real`, `dropped`, or `merged` in `people.review_status`, links distinct `real` appearances of the same person across pages via `same_person` without changing `review_status`, confirms or adds verified kinship links with rule provenance, and marks wrong model proposals `rejected` without deleting rows. Each decision records its date, reason, and source (`editor`, `editor_rule`, or `assistant`). Applying the ledger never deletes rows and never mutates shared `source_passages`; name fixes create a new ledger-owned passage verified against the printed layout runs.

### Jeojok
South Korea's closed pre-2008 household family register (`제적등본`, spanning roughly 1909–2007), legally restricted to lineal relatives rather than general public or third-party lookup.

### Sajo
The four-ancestor block (`사조`, 四祖) recorded in Joseon examination rosters (*bangmok*) and household documents — naming a person's father, paternal grandfather, paternal great-grandfather, and maternal grandfather — which allows one verified record to anchor four consecutive generations.

### Lineage Proof Scorecard
The project's graded sliding-scale depth summary for Step 9, reporting unbroken lineage depth backward from Generation 32 separately from earlier anchored segments across Gold (independent government/archival), Silver (independent non-clan corroboration), and Bronze (earlier clan print edition) evidence tiers.
