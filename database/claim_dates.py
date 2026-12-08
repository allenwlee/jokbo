"""Read explicit year/month/day precision from a literal Hanja date statement,
and say why a date quote cannot be trusted as written."""
import calendar
from datetime import date
import re

DIGITS = str.maketrans('〇○零一二三四五六七八九','000123456789')
YEAR = re.compile(r'(?<![0-9])([0-9]{3,4})年')
ANY_YEAR = re.compile(r'(?<![0-9])([0-9]+)年')
MONTH = re.compile(r'(?:陽|陰)?(閏)?(正|元|冬|臘|[0-9十廿]{1,3})月')
DAY = re.compile(r'(初?[0-9十廿卅]{1,4})日')
STEMS = '甲乙丙丁戊己庚辛壬癸'
BRANCHES = '子丑寅卯辰巳午未申酉戌亥'
EVENTS = {'生': 'birth', '卒': 'death'}
EPOCH = date(1970, 1, 1)
GREGORIAN_ADOPTION_YEAR = 1896

# Inclusive year ranges for Korean and Chinese reign eras appearing in genealogies.
# Every Joseon reign lasted <= 52 years, so every (era, ganji) pair maps to at most one year.
ERA_RANGES = {
    '太宗': (1400, 1418), '世宗': (1418, 1450), '世廟': (1418, 1450),
    '成宗': (1469, 1494), '成廟': (1469, 1494), '中宗': (1506, 1544), '中廟': (1506, 1544),
    '明宗': (1545, 1567), '明廟': (1545, 1567), '宣祖': (1567, 1608), '宣廟': (1567, 1608),
    '天啓': (1621, 1627), '仁祖': (1623, 1649), '仁廟': (1623, 1649),
    '孝宗': (1649, 1659), '孝廟': (1649, 1659), '顯宗': (1659, 1674), '顯廟': (1659, 1674),
    '肅宗': (1674, 1720), '肅廟': (1674, 1720), '景宗': (1720, 1724), '景廟': (1720, 1724),
    '英祖': (1724, 1776), '英廟': (1724, 1776), '正祖': (1776, 1800), '正廟': (1776, 1800),
    '純祖': (1800, 1834), '純廟': (1800, 1834), '憲宗': (1834, 1849), '憲廟': (1834, 1849),
    '哲宗': (1849, 1863), '哲廟': (1849, 1863), '高宗': (1864, 1907), '高廟': (1864, 1907),
    '光緖': (1875, 1908), '光緒': (1875, 1908), '隆熙': (1907, 1910),
    '嘉靖': (1522, 1566), '萬曆': (1573, 1620), '崇禎': (1628, 1644),
}
ERA_RE = re.compile('|'.join(sorted(ERA_RANGES, key=len, reverse=True)))


def ganji(year):
    """The sexagenary (cycle-year) label of a common-era year, e.g. 1958 -> 戊戌."""
    n = (year - 4) % 60
    return STEMS[n % 10] + BRANCHES[n % 12]


def ganji_pairs(text):
    return [text[i:i + 2] for i in range(len(text) - 1) if text[i] in STEMS and text[i + 1] in BRANCHES]


def integer(s):
    s=s.removeprefix('初').replace('廿','2十').replace('卅','3十')
    if s in ('正','元'): return 1
    if s in ('冬','臘'): return {'冬':11,'臘':12}[s]
    if s.count('十')==1:
        tens,ones=s.split('十')
        if len(tens)>1 or len(ones)>1:return None
        return int(tens or 1)*10+int(ones or 0)
    return int(s) if s.isdecimal() else None


def recorded_date(quote):
    """A three-digit year is kept as written (958 -> '0958'): some genealogies really
    record years before 1000. check_date says whether it is more likely a dropped 一."""
    text=quote.translate(DIGITS)
    years=list(YEAR.finditer(text))
    if len(years)!=1:return None,None,None
    year=years[0]
    date=year[1].zfill(4)
    after=text[year.end():]
    month=MONTH.match(after)
    if not month:return date,'year',None
    m=integer(month[2])
    if not m or m>12:return date,'year',None
    date+=f'-{m:02}'
    day=DAY.match(after[month.end():])
    if not day:return date,'month',bool(month[1])
    d=integer(day[1])
    if not d or d>31:return date,'month',bool(month[1])
    return date+f'-{d:02}','day',bool(month[1])


def check_date(quote):
    """Check one date statement as written. Returns (event, problems).

    event is 'birth' or 'death' from the statement's closing 生 or 卒, or None.
    problems lists reasons to re-read the source before trusting the date:
      dropped-leading-one     a three-digit year whose cycle-year label fits the year
                              plus 1000, not the year itself: 戊戌九五八 is 1958 (戊戌),
                              not 958 (戊午)
      short-year-unconfirmed  a three-digit year with no cycle-year label to confirm it.
                              Early ancestors can have such years, so this is a prompt
                              to check the scan and the column, not a rejection
      year-length             a year of one, two, or five or more numerals
      cycle-mismatch          a cycle-year label that fits neither reading of the year
      no-event-marker         no closing 生 or 卒, so the fact type is a guess
    A statement with no problems can still be wrong: a dropped 一 in 十一月 leaves a
    valid month. Only a column-length check sees that.
    """
    text = quote.translate(DIGITS)
    problems = []
    years = [m[1] for m in ANY_YEAR.finditer(text)]
    labels = ganji_pairs(quote)
    if any(len(y) not in (3, 4) for y in years):
        problems.append('year-length')
    year = next((int(y) for y in years if len(y) in (3, 4)), None)
    if year is not None and year < 1000:
        if labels and all(p == ganji(year + 1000) for p in labels):
            problems.append('dropped-leading-one')
        elif not labels:
            problems.append('short-year-unconfirmed')
        elif any(p != ganji(year) for p in labels):
            problems.append('cycle-mismatch')
    elif year is not None and any(p != ganji(year) for p in labels):
        problems.append('cycle-mismatch')
    markers = [c for c in quote if c in EVENTS]
    if not markers:
        problems.append('no-event-marker')
    return (EVENTS[markers[-1]] if markers else None), problems


def find_era(quote):
    m = ERA_RE.search(quote or '')
    return m.group(0) if m else None


def era_ganji_year(era, pair):
    """Unique calendar year matching ``pair`` inside ``era``'s inclusive range, or None."""
    bounds = ERA_RANGES.get(era)
    if not bounds or not pair:
        return None
    lo, hi = bounds
    hits = [y for y in range(lo, hi + 1) if ganji(y) == pair]
    return hits[0] if len(hits) == 1 else None


def gregorian_day_bounds(rec_date):
    """Inclusive (start_day, end_day) offset from 1970-01-01 for YYYY, YYYY-MM, or YYYY-MM-DD."""
    if not rec_date:
        return None, None
    parts = rec_date.split('-')
    try:
        y = int(parts[0])
        if y < 1:
            return None, None
        if len(parts) == 1:
            d0, d1 = date(y, 1, 1), date(y, 12, 31)
        elif len(parts) == 2:
            m = int(parts[1])
            d0, d1 = date(y, m, 1), date(y, m, calendar.monthrange(y, m)[1])
        elif len(parts) == 3:
            m, d = int(parts[1]), int(parts[2])
            d0 = d1 = date(y, m, d)
        else:
            return None, None
        return (d0 - EPOCH).days, (d1 - EPOCH).days
    except ValueError:
        return None, None


def parse_date_fields(quote):
    """Compute normalized date columns from a verbatim Hanja date quote (never mutating quote)."""
    quote = quote or ''
    text = quote.translate(DIGITS)
    era = find_era(quote)
    pairs = ganji_pairs(quote)
    cyc = pairs[0] if pairs else None
    _, probs = check_date(quote)
    year_probs = [p for p in probs if p != 'no-event-marker']

    rec, prec, leap = recorded_date(quote)
    # If no explicit year but an explicit reign era + ganji pair uniquely resolves the year:
    if rec is None and era and cyc and not year_probs:
        ey = era_ganji_year(era, cyc)
        if ey is not None:
            rec, prec = f'{ey:04d}', 'year'
            # Check for month/day after the ganji pair in the quote
            idx = quote.find(cyc)
            after = text[idx + len(cyc):] if idx >= 0 else ''
            m_match = MONTH.match(after)
            if m_match:
                m = integer(m_match[2])
                if m and 1 <= m <= 12:
                    rec += f'-{m:02d}'
                    prec = 'month'
                    leap = bool(m_match[1])
                    d_match = DAY.match(after[m_match.end():])
                    if d_match:
                        d = integer(d_match[1])
                        if d and 1 <= d <= 31:
                            rec += f'-{d:02d}'
                            prec = 'day'

    # Also detect standalone leap marker even when no year was parsed
    if leap is None and '閏' in quote:
        leap = True

    year_num = int(rec[:4]) if rec and len(rec) >= 4 and rec[:4].isdigit() else None

    # Calendar classification (Step 8 D2 source-faithful policy)
    if '陽' in quote:
        cal, cal_basis = 'gregorian', 'explicit'
    elif '陰' in quote or leap:
        cal, cal_basis = 'lunisolar', 'explicit'
    elif (year_num is not None and 1000 <= year_num < GREGORIAN_ADOPTION_YEAR) or (era and era != '隆熙' and year_num is None):
        cal, cal_basis = 'lunisolar', 'historical_context'
    elif year_num is not None or cyc or MONTH.search(text):
        cal, cal_basis = 'unknown', 'unknown'
    else:
        cal, cal_basis = None, None

    if year_probs or (era and cyc and rec is None):
        certainty = 'uncertain'
    elif rec is not None:
        certainty = 'stated'
    elif cyc or MONTH.search(text):
        certainty = 'stated'
    else:
        certainty = None

    luni_date = rec if (cal == 'lunisolar' and rec is not None) else None
    leap_int = 1 if leap is True else (0 if (cal == 'lunisolar' and prec in ('month', 'day')) else None)
    g_start = g_end = g_method = None
    if cal == 'gregorian' and rec is not None and not year_probs:
        g_start, g_end = gregorian_day_bounds(rec)
        if g_start is not None:
            g_method = 'explicit_gregorian'

    return dict(
        recorded_date=rec,
        source_date_precision=prec,
        source_date_certainty=certainty,
        source_era_label=era,
        source_cyclical_year=cyc,
        lunisolar_leap_month=leap_int,
        source_calendar=cal,
        source_calendar_basis=cal_basis,
        lunisolar_date=luni_date,
        gregorian_date_start_day=g_start,
        gregorian_date_end_day=g_end,
        gregorian_conversion_method=g_method,
    )
