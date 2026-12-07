# A model's label is not a kind

Appendix items: 37, 38, 39. Dates: 30 November and 7 December 2026 (JST).

Terms used here:

- A **fact** is one statement read from an entry, such as a birth date or a grave. Each fact stores the exact printed text it came from (the quote).
- A **label** is the free-form name a model reader gave a fact, such as `birth_year_sex_ganji`. It is kept unchanged.
- A **kind** is one category from a short fixed list, such as `birth`, `burial` or `education`, stored beside the label.
- The book introduces relatives with one-character markers: 子 (son), 女 (daughter), 配 (wife) and 父 (father). "X人" after a name gives a clan seat, the family's ancestral home (全州人, "of the Jeonju clan seat"). 卒 means "died", but 大卒 means "university graduate".
- A **reference sample** is a fixed set of real rows, chosen by a written rule and never redrawn, that a person checks by hand.

## Summary

**Item 37 (challenge): 158 labels for one book.** The model readers labeled the book's 4,732 facts with 158 different strings. An entry's own birth alone was stored under 15 of them, from `birth` to `birth_year_sex_ganji`. Nothing could count births without knowing every spelling. On 30 November each label was mapped to one kind in a shared list of 40, the labels were kept, and a 300-row reference sample was frozen for a person to check.

**Item 38: one label covered several kinds.** The check on 7 December found that the five largest labels (`birth`, `death`, `burial`, `name_variant`, `page_reference`, 2,740 facts) were right in all 55 of their sampled rows. The errors sat in smaller labels that the models had used for several things:

- `kinship_role` held both a son marker with his name (in the form 子明德, "son: Myeong-deok"; names here are made up) and a wife's father (父正植, "her father: Jeong-sik"). These belong to different kinds.
- `place` held clan seats in 7 of 10 sampled rows, and residences in the rest.
- `title` held a preface writer's signature (謹序, "respectfully prefaced"), a section heading (發刊辭, "publication foreword"), men's official ranks and wives' honorific titles.
- 11 facts reading 大卒, "university graduate", or a named university followed by 大卒, were stored as deaths, because 卒 alone means "died". None of them had a date.
- On the index pages, 30 page numbers such as 五三 (53) were stored as births. None became a year.

Mapping by label can only send all of a label's rows to one kind. Under the 30 November mapping, 233 of the 300 sample rows had the right kind.

**Item 39: facts on the wrong person, and kinds that said whose fact it was.** Eighteen facts about a wife or her father (a birth, death, burial or education) were stored on another person's record, usually the husband's. So that the privacy check would not read a wife's birth as her husband's, the first kind list gave these facts their own kinds, such as `spouse_birth` and `in_law_birth`. The review rejected that design. A fact belongs on the record of the person it describes, and whose fact it is follows from that record and its relationship link, not from the kind.

The same review found how the book places a wife's dates: they follow her father's name (配 clan 父 name date). In one entry the husband was born in 1839, and the date after his wife's father's name was 1840, too early for the father. Both facts that had been labeled as a father-in-law's birth were the wife's own.

## Impact

Wrong kinds give wrong counts and searches. A count of deaths included university graduates. A search for clan seats missed 21 of them. "Her father" was counted as the entry's own kinship.

Five of the misplaced wives' births are 1920 or earlier. While a wife's birth sits on another record, the privacy register cannot date her, so she can stay restricted even though she could be public. This is the same effect as the misplaced dates in [years lose their leading 一](2026-11-28-221257-years-lose-their-leading-one.md).

The son and daughter markers barely became data. The book prints 子 or 女 at the start of 1,098 entries (766 sons and 332 daughters). Only 139 became facts, 9 of them as `sex`. Only 2 of the 977 child-to-parent links record which it was.

## How it was noticed

The 300 sample rows were shown on a review page, each with its printed context and the kind the mapping gave it. The coding assistant read every row first and flagged 64 whose kind looked wrong, each with a suggested kind and a reason. The maintainer then answered six questions about the list itself. Most flagged rows followed from those answers, because most errors came from a few labels.

Two of the maintainer's questions changed the design. The first was "how could there be only 9 sex rows?" Following it showed the 1,098 printed markers and the 139 facts. The second was why a wife's burial needed its own kind instead of being a burial on her own record. Answering it showed that those kinds existed only to work around the 18 misplaced facts.

## Root cause

- The first extraction prompts suggested a few fact types but accepted any name. The fixed list was added to the prompts only on 30 November, after the whole book had been read.
- A label records what one model thought about one row. It is not a consistent category, and a mapping can only treat a label as a whole.
- The same printed character means different things in different places: 卒 "died" or the end of a degree; 父 "her father" after a wife, or "birth father" in 生父 for an adopted son.
- Readers attached each fact to whichever person was in front of them, often the husband.
- The stage that introduced kinds was only allowed to add the kind column, not to move a fact to another person, so it encoded "whose" in the kind as a stopgap.

## Fix

- The kind list (`book-config/fact-kinds.toml`) now has 39 kinds and maps every label. No fact is `unmapped`.
- Rules on the quote itself run after the label lookup (`text_rule` and `refine` in `database/fact_kinds.py`). Each has a test with the case it fixes and the case it must leave alone:
  - a degree ending in 卒 with no date is `education`, and a bare 卒 is `death`. A cycle-year death such as 甲子卒 is left alone;
  - a quote starting with 父 is `in_law_father`, unless 生父 (birth father), 系父 or 養父 (adoptive father) is printed just before it. A date ending 日生 followed by 父 is not 生父;
  - a bare 配 is `spouse_designation`;
  - a place followed by 人 is `clan_seat`, never 夫人, which ends a wife's title;
  - a 子 or 女 marker, alone or with a child's name, is `kinship_role`. Courtesy names are skipped, because one can itself begin with 子.
- Decisions on the list: a child's sex is read from the 子 or 女 marker, not stored as a second fact; headings and table titles are `other`; a new kind, `source_citation`, keeps notes such as 事載麗史, "recorded in the Goryeo history", as pointers to outside sources; courtesy and alternate names are `name_variant`, and their type stays in the quote and in the names table.
- The mapping and rules were applied to a working build of the database. Only the kind (369 facts) and the duplicate grouping (8 facts) changed. The build now agrees with the reviewed sample on 275 of 300 rows. The other 25 are single rows under mixed labels, three of them index page numbers. They will be fixed one at a time when each person record is checked against the scan.
- Agreed, not yet done: move the 18 misplaced facts to the right person, creating a record with no printed name where none exists, and then retire the six kinds that say whose fact it is. Separately, record son or daughter on every child-to-parent link from the printed marker.

The kind list and its code belong to a later release stage of this repository.

## Lesson

Do not let a model's label be your category. Give the reader the fixed list before it reads, keep its label anyway, map it, and check the mapping by hand on a fixed sample.

Measure per label, not overall. Here the large labels were perfect and several small ones were half wrong. An overall score would have hidden that.

When a label is mixed, read the printed text. Markers such as 子, 女, 配 and 父 are fixed by the book's conventions, so a short rule on the quote settles what no label lookup can. Test each rule against its exception.

Put each fact on the person it describes. Writing "whose fact" into the kind hides the misplaced fact, and it can keep a person restricted who could be public.

Check how much of what the book prints reaches the database. Every child entry here prints son or daughter, and almost none of it was stored.

Record who decided each reviewed row. In this review, 5 rows were set by the maintainer one by one, 39 followed from the maintainer's decisions, 234 were read by the assistant and shown unchanged, and 22 were read by the assistant only.

## Evidence

- The 30 November run record for the kind list: the 158 labels, the 40 kinds and the frozen 300-row sample.
- The 7 December review record: the sample with each row's reviewed kind, the review page, the maintainer's exported answers, and the apply receipt with the database fingerprints before and after.
- No model API calls were made for the review. The rows were read in a coding-assistant session.
