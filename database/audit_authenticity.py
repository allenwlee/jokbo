"""Run internal database authenticity & anomaly checks for Step 11.

Measures all 10 criteria from ``research/2026-12-08-jokbo-authenticity-checklist.md``
against the working SQLite edition and writes a structured JSON report.

    python3 database/audit_authenticity.py WORK/jokbo.sqlite --out OUT.json
"""
import argparse
from collections import Counter, defaultdict
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import re
import sqlite3

from import_readings import JST


def _same_person_canon(db):
    uf = {r[0]: r[0] for r in db.execute("select id from people where review_status = 'real'")}

    def find(x):
        while uf[x] != x:
            uf[x] = uf[uf[x]]
            x = uf[x]
        return x

    for a, b in db.execute(
        "select person_id, related_person_id from relationships "
        "where relationship_type = 'same_person' and coalesce(review_status, '') != 'rejected' "
        "and related_person_id is not null"
    ):
        if a in uf and b in uf:
            ra, rb = find(a), find(b)
            if ra != rb:
                uf[max(ra, rb)] = min(ra, rb)
    canon = {k: find(k) for k in uf}
    members = defaultdict(list)
    for p, c in canon.items():
        members[c].append(p)
    return canon, members


def audit_db(db):
    """Compute quantitative metrics for all 10 Step 11 authenticity criteria."""
    canon, members = _same_person_canon(db)
    people_sex = dict(db.execute("select id, sex from people where review_status = 'real'"))

    # Per-distinct-person attributes
    gen_of = {}
    bgen_of = {}
    dob_of = defaultdict(list)
    dod_of = defaultdict(list)
    facts_by_cid = defaultdict(list)  # cid -> [(fact_kind, original_text, recorded_date, place_id)]
    for pid, fk, orig, rdate, plid, rev in db.execute(
        'select person_id, fact_kind, original_text, recorded_date, place_id, review_status from facts'
    ):
        if pid not in canon:
            continue
        cid = canon[pid]
        facts_by_cid[cid].append((fk, orig, rdate, plid, rev))
        if fk == 'generation' and orig and orig.isdigit():
            gen_of[cid] = int(orig)
        elif fk == 'branch_generation' and orig and orig.isdigit():
            bgen_of[cid] = int(orig)
        elif fk == 'birth' and rdate and len(rdate) >= 4 and rdate[:4].isdigit():
            dob_of[cid].append(rdate)
        elif fk == 'death' and rdate and len(rdate) >= 4 and rdate[:4].isdigit():
            dod_of[cid].append(rdate)

    # Primary ko-Hani name per distinct person
    primary_hani = {}
    for cid, m in members.items():
        ph = ','.join('?' for _ in m)
        row = db.execute(
            f"select nf.text from names n join name_forms nf on nf.name_id = n.id "
            f"where n.person_id in ({ph}) and nf.language_tag = 'ko-Hani' and nf.text != '' "
            f"order by case n.kind when 'source_appearance' then 0 when 'given_name' then 1 else 2 end, "
            f"length(nf.text) desc, n.id limit 1",
            m,
        ).fetchone()
        primary_hani[cid] = row[0] if row else ''

    # Agnatic descendants (Lee patrilineal line)
    children_of = defaultdict(set)
    spouses_of = defaultdict(set)
    daughters_of = defaultdict(set)
    fil_of = defaultdict(set)
    for a, b, rt, basis, olbl in db.execute(
        "select person_id, related_person_id, relationship_type, relationship_basis, original_label "
        "from relationships where coalesce(review_status, '') != 'rejected' and related_person_id is not null"
    ):
        if a not in canon or b not in canon:
            continue
        ca, cb = canon[a], canon[b]
        if ca == cb:
            continue
        if rt == 'parent' and basis not in ('inferred_sole_wife',):
            children_of[cb].add(ca)
            if olbl == '女':
                daughters_of[cb].add(ca)
            if olbl == '父':
                fil_of[ca].add(cb)
        elif rt == 'spouse':
            spouses_of[ca].add(cb)
            spouses_of[cb].add(ca)

    agnatic = set()
    founder = next(
        (cid for cid in sorted(members) if gen_of.get(cid) == 1 and people_sex.get(cid) == 'male'),
        None,
    )
    if founder is not None:
        stack = [founder]
        agnatic.add(founder)
        while stack:
            u = stack.pop()
            if people_sex.get(u) != 'male':
                continue
            for ch in children_of.get(u, ()):
                if ch not in agnatic:
                    agnatic.add(ch)
                    stack.append(ch)

    # C1: Population curve by generation & birth century
    pop_by_gen = Counter()
    agnatic_by_gen = Counter()
    births_by_century = Counter()
    for cid in members:
        g = gen_of.get(cid)
        if g is not None:
            pop_by_gen[g] += 1
            if cid in agnatic:
                agnatic_by_gen[g] += 1
        if dob_of[cid]:
            y = min(int(d[:4]) for d in dob_of[cid])
            births_by_century[f'{(y // 100) * 100}s'] += 1

    # C2: Bridge to famous historical ancestors (Gens 1-20 record density)
    early_bridge = []
    for g in range(1, 21):
        cids = sorted(cid for cid in agnatic if gen_of.get(cid) == g)
        with_office = sum(1 for c in cids if any(fk in ('office', 'honour', 'exam') for fk, *_ in facts_by_cid[c]))
        with_burial = sum(1 for c in cids if any(fk == 'burial' for fk, *_ in facts_by_cid[c]))
        with_dob = sum(1 for c in cids if dob_of[c])
        with_wife = sum(1 for c in cids if any(people_sex.get(s) == 'female' for s in spouses_of[c]))
        early_bridge.append({
            'gen': g,
            'agnatic_count': len(cids),
            'names': [primary_hani[c] for c in cids[:6]],
            'with_office_or_honour': with_office,
            'with_burial': with_burial,
            'with_dob': with_dob,
            'with_wife': with_wife,
        })

    # C3: Generation-name character (hangnyeol-ja) uniformity by generation (agnatic males, 2-char names)
    hangnyeol_curve = []
    for g in range(1, 33):
        males = [c for c in agnatic if gen_of.get(c) == g and people_sex.get(c) == 'male']
        two_char = [primary_hani[c] for c in males if len(primary_hani[c]) == 2 and not primary_hani[c].startswith('李')]
        if not two_char:
            hangnyeol_curve.append({'gen': g, 'males': len(males), 'two_char': 0, 'top_char': None, 'top_share': 0.0})
            continue
        char_counts = Counter()
        for nm in two_char:
            for ch in set(nm):
                char_counts[ch] += 1
        top_ch, top_n = char_counts.most_common(1)[0]
        hangnyeol_curve.append({
            'gen': g,
            'males': len(males),
            'two_char': len(two_char),
            'top_char': top_ch,
            'top_count': top_n,
            'top_share': round(100.0 * top_n / len(two_char), 1),
        })

    # C4: Women & in-law completeness by generation band
    women_by_band = []
    for label, lo, hi in [('Gens 1-14', 1, 14), ('Gens 15-20', 15, 20), ('Gens 21-25', 21, 25), ('Gens 26-29', 26, 29), ('Gens 30-32', 30, 32)]:
        males = [c for c in agnatic if gen_of.get(c) is not None and lo <= gen_of[c] <= hi and people_sex.get(c) == 'male']
        daughters = [c for c in agnatic if gen_of.get(c) is not None and lo <= gen_of[c] <= hi and people_sex.get(c) == 'female']
        married_males = [c for c in males if any(people_sex.get(s) == 'female' for s in spouses_of[c])]
        wives = {s for c in males for s in spouses_of[c] if people_sex.get(s) == 'female'}
        wives_with_clan = sum(1 for w in wives if any(fk == 'clan_seat' for fk, *_ in facts_by_cid[w]))
        wives_with_fil = sum(1 for w in wives if fil_of.get(w))
        women_by_band.append({
            'band': label,
            'agnatic_males': len(males),
            'agnatic_daughters': len(daughters),
            'males_with_wife': len(married_males),
            'wives': len(wives),
            'wives_with_clan_seat': wives_with_clan,
            'wives_with_father_recorded': wives_with_fil,
        })

    # C5 & C9: Senior offices, honours, and exam records (for external archive verification)
    exam_re = re.compile(r'文科|武科|進士|生員|登第|及第|司馬|科')
    offices_and_exams = []
    for cid in sorted(members, key=lambda c: (gen_of.get(c) or 99, c)):
        for fk, orig, rdate, plid, rev in facts_by_cid[cid]:
            if fk in ('office', 'honour', 'exam') or (fk == 'biography' and exam_re.search(orig or '')):
                offices_and_exams.append({
                    'cid': cid,
                    'gen': gen_of.get(cid),
                    'name': primary_hani[cid],
                    'dob': min(dob_of[cid]) if dob_of[cid] else None,
                    'fact_kind': fk,
                    'original_text': orig,
                })

    # C6: Grave locations & stele / marker mentions
    stele_markers = []
    burials_total = 0
    burials_linked = 0
    for cid, flist in facts_by_cid.items():
        for fk, orig, rdate, plid, rev in flist:
            if fk == 'burial':
                burials_total += 1
                if plid is not None:
                    burials_linked += 1
                if any(k in (orig or '') for k in ('表石', '碑', '立石', '碣', '誌')):
                    stele_markers.append({'cid': cid, 'gen': gen_of.get(cid), 'name': primary_hani[cid], 'kind': fk, 'text': orig})
            elif fk == 'grave_marker':
                stele_markers.append({'cid': cid, 'gen': gen_of.get(cid), 'name': primary_hani[cid], 'kind': fk, 'text': orig})

    # C8: Duplicate historical personas check (identical full YYYY-MM-DD birth dates or identical non-trivial office strings)
    by_full_dob = defaultdict(list)
    for cid, dlist in dob_of.items():
        for d in set(dlist):
            if len(d) == 10:  # YYYY-MM-DD
                by_full_dob[d].append((cid, gen_of.get(cid), primary_hani[cid]))
    dup_full_dobs = [
        {'dob': d, 'people': [{'cid': c, 'gen': g, 'name': nm} for c, g, nm in plist]}
        for d, plist in sorted(by_full_dob.items())
        if len(plist) > 1
    ]
    by_office_text = defaultdict(list)
    for cid, flist in facts_by_cid.items():
        for fk, orig, *_ in flist:
            if fk == 'office' and orig and len(orig) >= 5:
                by_office_text[orig].append((cid, gen_of.get(cid), primary_hani[cid]))
    dup_offices = [
        {'office': txt, 'people': [{'cid': c, 'gen': g, 'name': nm} for c, g, nm in set(plist)]}
        for txt, plist in sorted(by_office_text.items())
        if len({c for c, _, _ in plist}) > 1
    ]

    # C10: Honest imperfections (childless males, unnamed entries, untitled Joseon rate, lost-name markers)
    childless_agnatic_males_pre29 = sum(
        1 for c in agnatic
        if people_sex.get(c) == 'male' and gen_of.get(c) is not None and 10 <= gen_of[c] <= 28 and not children_of.get(c)
    )
    agnatic_males_pre29 = sum(
        1 for c in agnatic
        if people_sex.get(c) == 'male' and gen_of.get(c) is not None and 10 <= gen_of[c] <= 28
    )
    unnamed_real = sum(1 for c in members if not primary_hani[c])
    untitled_20_28 = sum(
        1 for c in agnatic
        if gen_of.get(c) is not None and 20 <= gen_of[c] <= 28
        and not any(fk in ('office', 'honour', 'exam') for fk, *_ in facts_by_cid[c])
    )
    total_20_28 = sum(1 for c in agnatic if gen_of.get(c) is not None and 20 <= gen_of[c] <= 28)

    return {
        'generated_jst': datetime.now(JST).isoformat(),
        'totals': {
            'distinct_people': len(members),
            'agnatic_descendants': len(agnatic),
        },
        'c1_population_curve': {
            'by_generation': {str(g): {'all': pop_by_gen[g], 'agnatic': agnatic_by_gen[g]} for g in sorted(pop_by_gen)},
            'births_by_century': dict(sorted(births_by_century.items())),
        },
        'c2_early_bridge_gens_1_20': early_bridge,
        'c3_hangnyeol_ja_curve': hangnyeol_curve,
        'c4_women_by_band': women_by_band,
        'c5_c9_offices_honours_exams_count': len(offices_and_exams),
        'c5_c9_exams': [r for r in offices_and_exams if r['fact_kind'] == 'exam' or exam_re.search(r['original_text'] or '')],
        'c6_burials': {
            'total_burial_facts': burials_total,
            'linked_to_place': burials_linked,
            'stele_and_marker_mentions': stele_markers,
        },
        'c8_duplicates': {
            'shared_exact_birth_dates': dup_full_dobs,
            'shared_long_office_strings': dup_offices,
        },
        'c10_honest_imperfections': {
            'agnatic_males_gens_10_28': agnatic_males_pre29,
            'childless_agnatic_males_gens_10_28': childless_agnatic_males_pre29,
            'unnamed_distinct_people': unnamed_real,
            'untitled_agnatic_gens_20_28': untitled_20_28,
            'total_agnatic_gens_20_28': total_20_28,
            'untitled_rate_gens_20_28_pct': round(100.0 * untitled_20_28 / total_20_28, 1) if total_20_28 else 0.0,
        },
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description='Run Step 11 internal authenticity audit.')
    parser.add_argument('edition', type=Path)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args(argv)
    with closing(sqlite3.connect(args.edition)) as db:
        report = audit_db(db)
    args.out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f'Wrote {args.out}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
