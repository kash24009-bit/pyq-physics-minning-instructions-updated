#!/usr/bin/env python3
"""Teacher edition of the Physics Instructor files (her request of 2026-12-12).

Reads only the vault (/home/claude/vault) and the I-1 files (outputs/instructor/PHY),
writes only outputs/instructor/PHY/teacher/.  Every number on the pages is copied from
the I-1 files or computed here from the vault; nothing is typed.

  python3 phy_teacher_edition.py build
  python3 phy_teacher_edition.py check
"""
import csv, hashlib, json, re, subprocess, sys, collections as C
from pathlib import Path

VAULT = Path('/home/claude/vault')
REPO = Path('/home/user/pyq-physics-minning-instructions-updated')
I1 = REPO / 'outputs/instructor/PHY'
OUT = I1 / 'teacher'
CH_CAP, OV_CAP = 25 * 1024, 10 * 1024  # KB as GitHub shows file sizes (1 KB = 1024 bytes)
BOARD = {'MAIN', 'COMPT', 'T2'}
TYPE = {'MCQ': 'multiple choice', 'AR': 'assertion-reason', 'DEF': 'definition',
        'CON': 'explanation', 'PRD': 'what happens if', 'NUM': 'numerical',
        'DRV': 'derivation', 'DGM': 'diagram', 'GRF': 'graph', 'CMP': 'comparison',
        'DEV': 'device working', 'EXP': 'experiment-based'}


def rows(p):
    with open(p, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def load():
    inst = {r['instance_id']: dict(r) for r in rows(VAULT / 'l1/INSTANCES.csv')}
    cls_raw = {r['instance_id']: dict(r) for r in rows(VAULT / 'j/CLASSIFY.csv')}
    cls = {k: dict(v) for k, v in cls_raw.items()}
    cases = {r['case_id']: dict(r) for r in rows(VAULT / 'l1/CASES.csv')}
    # Layer 1 is append-only: corrections live in ERRATA and are applied on read, in order.
    errata = rows(VAULT / 'l1/ERRATA.csv')
    tables = {'l1/INSTANCES.csv': inst, 'j/CLASSIFY.csv': cls, 'l1/CASES.csv': cases}
    corrected = set()
    for e in errata:
        t = tables.get(e['file'])
        if t is not None and e['row_id'] in t and e['field'] in t[e['row_id']]:
            if e['file'] == 'j/CLASSIFY.csv' and e['field'] == 'code' \
                    and t[e['row_id']]['code'] != e['new']:
                corrected.add(e['row_id'])
            t[e['row_id']][e['field']] = e['new']
    reg = {r['code']: r for r in rows(VAULT / 'j/REGISTRY.csv')}

    def resolve(c):
        seen = set()
        while c in reg and reg[c]['status'] == 'ALIAS' and c not in seen:
            seen.add(c)
            c = reg[c]['alias_of']
        return c

    def code_map(cl):
        return {k: resolve(cl[k]['code']) for k in inst if k in cl}

    tiers = rows(I1 / 'INSTRUCTOR-TIERS.csv')
    syl = rows(VAULT / 'j/SYLLABUS.csv')
    chname = {}
    for r in syl:
        chname.setdefault(r['chapter'], r['chapter_name'])
    pids = C.defaultdict(set)
    for i in inst.values():
        if i['exam'] != 'SQP':
            pids[(i['year'], i['paper_code'])].add(i['paper_id'])
    AMBIG.update(k for k, v in pids.items() if len(v) > 1)
    codes, codes_i1 = code_map(cls), code_map(cls_raw)
    corrected = {k for k in inst if codes.get(k) != codes_i1.get(k)}
    return dict(inst=inst, cls=cls, cases=cases, codes=codes, codes_i1=codes_i1,
                corrected=corrected, reg=reg, tiers=tiers, chname=chname)


AMBIG = set()  # (year, paper code) printed on more than one paper: the compartment one is marked "compt"


def paper_label(i):
    y, ex, pc, pid = i['year'], i['exam'], i['paper_code'], i['paper_id']
    if ex == 'SQP' or pid.endswith('-SQP'):
        m = re.match(r'SQP(\d\d)(\d\d)', pid)
        if m:
            return f'SQP 20{m.group(1)}-{m.group(2)}'
        term = 'Term 1' if pid.startswith('T1') else 'Term 2'
        return f'SQP 2021-22 {term}'
    return f'{y} · {pc}' + (' compt' if ex == 'COMPT' and (y, pc) in AMBIG else '')


def q_label(i):
    part = '-'.join(x for x in (i['part'] or '').split('-') if not re.fullmatch(r'd\d+', x))
    s = f"Q{int(i['q_no'])}" if i['q_no'].isdigit() else f"Q{i['q_no']}"
    if i['side']:
        s += f"({i['side']})"
    if part:
        s += f'({part})'
    return s


def ref(i):
    return f'{paper_label(i)} · {q_label(i)}'


EXAM_ORDER = {'MAIN': 0, 'COMPT': 1, 'T2': 0, 'SQP': 2}


def years_of(D, codes):
    y = C.defaultdict(set)
    for k, c in codes.items():
        i = D['inst'][k]
        if i['exam'] in BOARD:
            y[c].add(i['year'])
    return y


def proofs(D):
    by = C.defaultdict(list)
    for k, c in D['codes'].items():
        by[c].append(D['inst'][k])
    out = {}
    for c, lst in by.items():
        board = [i for i in lst if i['exam'] in BOARD]
        pool = board or [i for i in lst if i['exam'] == 'SQP']
        pool.sort(key=lambda i: (-int(i['year']), EXAM_ORDER.get(i['exam'], 3), i['vi_alt'] == 'y',
                                 i['paper_code'], i['instance_id']))
        def qkey(i):
            o = D['inst'].get(i['rel_to']) if i['rel'] == 'shuffle' and i['rel_to'] else i
            o = o or i
            return (o['paper_id'], o['q_no'])
        picked, groups, papers = [], set(), set()
        for distinct_paper in (True, False):
            for i in pool:
                if len(picked) == 3 or qkey(i) in groups or (distinct_paper and i['paper_id'] in papers):
                    continue
                groups.add(qkey(i)); papers.add(i['paper_id']); picked.append(i)
        picked.sort(key=lambda i: (-int(i['year']), EXAM_ORDER.get(i['exam'], 3), i['paper_code'], i['instance_id']))
        own, inside = set(), set()
        num = lambda m: m and re.fullmatch(r'\d+(\.\d+)?', m)
        for i in board:
            m = i['marks_part'] or ('' if i['part'] else i['q_marks_printed'])
            if num(m):
                own.add(float(m))
            elif num(i['q_marks_printed']):
                inside.add(float(i['q_marks_printed']))
        out[c] = (picked, (sorted(own), sorted(inside)), bool(board))
    return out


def yrun(y):
    y = sorted(int(x) for x in y)
    out, i = [], 0
    while i < len(y):
        j = i
        while j + 1 < len(y) and y[j + 1] == y[j] + 1:
            j += 1
        out.append(str(y[i]) if j == i else (f'{y[i]}, {y[j]}' if j == i + 1 else f'{y[i]}-{y[j]}'))
        i = j + 1
    return ', '.join(out)


def fmt_marks(ms):
    own, inside = ms
    def alt(v):
        v = ['%g' % m for m in v]
        return v[0] if len(v) == 1 else ', '.join(v[:-1]) + ' or ' + v[-1]

    def alt_h(v):
        v = ['%g' % m for m in v]
        return v[0] if len(v) == 1 else '-, '.join(v[:-1]) + '- or ' + v[-1]
    parts = []
    if own:
        parts.append(f"{alt(own)} mark{'' if own == [1.0] else 's'}")
    if inside:
        parts.append(f"{'or ' if own else ''}in {alt_h(inside)}-mark questions")
    return ', '.join(parts) if parts else 'marks not printed'


def calibration_lines():
    t = (I1 / 'INSTRUCTOR-CALIBRATION.md').read_text().splitlines()
    a = t.index('## Chance by score group (pooled over the backtest years)')
    b = next(k for k in range(a + 1, len(t)) if t[k].startswith('## '))
    groups = [l for l in t[a:b] if re.match(r'\| \d+ \| \d+ \| \d+% \| \d+% \|', l)]
    top = groups[-1].strip('|').split('|')
    top = [x.strip() for x in top]
    vs, year = [], None
    for l in t:
        m = re.match(r'Predicting (\d{4}):', l)
        if m:
            year = m.group(1)
        if l.startswith('| last year only |') and year and len(vs) < 3:
            p = [x.strip() for x in l.strip('|').split('|')]
            vs.append((year, p[2], p[3]))
            year = None
    trust = next(l for l in t if l.startswith('Patterns - trust'))
    return top, vs, trust


def build():
    D = load()
    OUT.mkdir(exist_ok=True)
    P = proofs(D)
    yv = years_of(D, D['codes'])
    byc = C.defaultdict(list)
    for r in D['tiers']:
        byc[r['chapter']].append(r)
    diffs = []
    sizes = {}
    for ch in sorted(byc):
        rs = byc[ch]
        keep = sorted([r for r in rs if r['keep_return'] != 'Return'], key=lambda r: int(r['rank']))
        ret = sorted([r for r in rs if r['keep_return'] == 'Return'], key=lambda r: int(r['rank']))
        hdr = next(l for l in (I1 / f'chapters/CH{ch}.md').read_text().splitlines() if l.startswith('Keep '))
        el = sorted({r['eligible_years'] for r in rs})
        L = [f"# Chapter {int(ch)} · {D['chname'].get(ch, '')} · teacher edition",
             '_Built by outputs/tools/phy_teacher_edition.py; never edit by hand._', '',
             f"{len(rs)} patterns ({hdr.split(' · chance')[0]}) in the tool's learning order: "
             'what is asked; kind; board years; marks; difficulty; PROOF, newest first ("compt": the compartment paper that shares a code).']
        if el == ['4']:
            L.append("The 2022 board paper (Term 2) did not cover this chapter, so years count of 4 (2023-2026).")
        L.append('')

        def line(n, r):
            c = r['code']
            y = sorted(yv.get(c, ()))
            ny = len(y)
            if len(y) == 1:
                asked = f"asked 1 of {r['eligible_years']}, in {y[0]}"
            elif y:
                asked = f"asked {ny} of {r['eligible_years']} ({yrun(y)}), last in {y[-1]}"
            else:
                asked = f"asked 0 of {r['eligible_years']} board years"
            note = ''
            if ' '.join(y) != r['years']:
                diffs.append((c, r['years'], ' '.join(y)))
                note = f" (I-1 counted {r['years'] or 'no board year'}, without a vault correction)"
            picked, marks, board = P.get(c, ([], [], False))
            pr = '; '.join(ref(i) for i in picked) if picked else 'no question left after a vault correction'
            if picked and not board:
                pr = 'sample paper only: ' + pr
            kind = TYPE.get(r['q_type'], r['q_type'])
            tier = ' · core' if r['keep_return'] == 'Keep - Core' else ''
            extra = f" · {r['reason']}" if r['keep_return'] == 'Return' and not r['reason'].startswith('lowest-chance') else ''
            name = re.sub(r'\s*\((MCQ|A-R)\)$', '', r['name'])
            return (f"{n}. {name}: {kind}; {asked}{note}; {fmt_marks(marks) if board else 'no board marks'}; "
                    f"{r['difficulty'].lower()}{tier}{extra}. PROOF: {pr} ({c})")

        n = 0
        L.append('## Learn, in this order')
        L.append('')
        for r in keep:
            n += 1
            L.append(line(n, r))
        if ret:
            L += ['', '## Returned by the tool (study after the list above)',
                  'Returned for the lowest chance (the bottom tenth) unless the line gives another reason.', '']
            for r in ret:
                n += 1
                L.append(line(n, r))
        p = OUT / f'CH{ch}.md'
        p.write_text('\n'.join(L) + '\n', encoding='utf-8')
        sizes[p.name] = p.stat().st_size

    # overview
    top, vs, trust = calibration_lines()
    tiers = D['tiers']
    cnt = C.Counter(r['keep_return'] for r in tiers)
    every = C.Counter(r['chapter'] for r in tiers if r['frequency'] == 'Every year')
    O = ['# Physics 2027 · teacher edition · overview',
         '_Built by outputs/tools/phy_teacher_edition.py from the vault and the I-1 files; never edit by hand._', '',
         '## How far to trust the order',
         f"The top group of patterns (group {top[0]}, {top[1]} patterns) came back {top[2]} of the time in the backtests "
         f"and held {top[3]} of the marks. Against simply studying what came last year, with the same number of patterns, "
         'the ranking covered (ranking vs last year): ' + '; '.join(f'{y} {b} vs {a}' for y, a, b in vs) +
         ". So the ranking is about as good as \"what came last year\": use it as a study order, not a forecast.",
         '', '## How to read a chapter file',
         'Every pattern once, numbered in the learning order: what it asks, the kind of question, '
         '"asked N of 5, last in <year>", the marks it came as, the difficulty, and PROOF: up to 3 real board questions, '
         'newest first, written as year · paper code · question. The code in brackets ends each line.', '',
         '## Chapters', '', '| chapter | patterns | learn | returned | asked every year |', '|---|---|---|---|---|']
    byc2 = C.defaultdict(C.Counter)
    for r in tiers:
        byc2[r['chapter']][r['keep_return'] != 'Return'] += 1
    for ch in sorted(byc2):
        O.append(f"| [{int(ch)} {D['chname'].get(ch, '')}](CH{ch}.md) | {sum(byc2[ch].values())} | {byc2[ch][True]} | "
                 f"{byc2[ch][False]} | {every.get(ch, 0)} |")
    O.append(f"| all | {len(tiers)} | {cnt['Keep - Core'] + cnt['Keep - Likely'] + cnt['Keep - Possible']} | {cnt['Return']} | "
             f"{sum(every.values())} |")
    if diffs:
        O += ['', f"Note: {len(diffs)} patterns show different years from the I-1 run, because vault corrections (ERRATA) moved {len(D['corrected'])} question parts "
              f"to another pattern and the I-1 tool read the pattern table without them; the chapter files show the corrected years and say so."]
    # Section D
    O += ['', '## Section D · case-study passages by chapter and year', '']
    groups = C.OrderedDict()
    for cid, cs in D['cases'].items():
        pid_rows = [i for i in D['inst'].values() if i['paper_id'] == cs['paper_id']]
        if not pid_rows:
            continue
        i0 = pid_rows[0]
        title = re.split(r'[:;(]|\. ', cs['context'])[0].strip().rstrip('.')
        if len(title) > 60:
            title = title[:60].rsplit(' ', 1)[0] + '…'
        key = (cs['chapter'], i0['year'], title)
        groups.setdefault(key, []).append((paper_label(i0), int(cs['q_no']) if cs['q_no'].isdigit() else cs['q_no']))
    for ch in sorted({k[0] for k in groups}):
        O.append(f"**{int(ch)} {D['chname'].get(ch, '')}**")
        for key in sorted([k for k in groups if k[0] == ch], key=lambda k: (-int(k[1]), k[2])):
            refs = groups[key]
            refs.sort(key=lambda x: x[0])
            yrs = sorted({p.split(' · ')[0] for p, q in refs})
            O.append(f"- {key[1]} · {key[2]}: " + ', '.join(f"{p.split(' · ', 1)[-1] if ' · ' in p else p} Q{q}" for p, q in refs))
        O.append('')
    p = OUT / 'PHYSICS-2027-OVERVIEW.md'
    p.write_text('\n'.join(O).rstrip() + '\n', encoding='utf-8')
    sizes[p.name] = p.stat().st_size
    for k, v in sizes.items():
        print(f'{k} {v / 1024:.1f} KB')
    print(f'patterns with corrected years: {len(diffs)}')


def check():
    D = load()
    res = []
    run = json.loads((I1 / 'INSTRUCTOR-RUN.json').read_text())
    # 1 references
    lab = C.defaultdict(set)
    for k, i in D['inst'].items():
        lab[ref(i)].add(k)
    bad, n = [], 0
    for p in sorted(OUT.glob('CH*.md')):
        for l in p.read_text().splitlines():
            m = re.match(r'\d+\. .* PROOF: (.*) \((PH-\d\d-\d{3})\)$', l)
            if not m:
                continue
            body = m.group(1).replace('sample paper only: ', '')
            if body.startswith('no question left'):
                continue
            for rf in body.split('; '):
                n += 1
                ids = lab.get(rf, set())
                if not any(D['codes'].get(k) == m.group(2) for k in ids):
                    bad.append((p.name, rf, m.group(2)))
    res.append(('every question reference exists in INSTANCES and carries its pattern', not bad, f'{n} references, {len(bad)} not found {bad[:3]}'))
    # 2 counts
    ok, msg = True, []
    tiers = D['tiers']
    tot = 0
    seen = C.Counter()
    for ch in sorted({r['chapter'] for r in tiers}):
        t = (OUT / f'CH{ch}.md').read_text()
        codes = re.findall(r'\((PH-\d\d-\d{3})\)$', t, re.M)
        seen.update(codes)
        want = sorted(r['code'] for r in tiers if r['chapter'] == ch)
        hdr = next(l for l in (I1 / f'chapters/CH{ch}.md').read_text().splitlines() if l.startswith('Keep '))
        k, rt = map(int, re.match(r'Keep (\d+) · Return (\d+)', hdr).groups())
        learn = len(re.findall(r'^\d+\. ', t.split('## Returned')[0], re.M))
        returned = len(re.findall(r'^\d+\. ', t.split('## Returned')[1], re.M)) if '## Returned' in t else 0
        if sorted(codes) != want or learn != k or returned != rt:
            ok = False
            msg.append(f'CH{ch}')
        tot += len(codes)
    rep = (I1 / 'INSTRUCTOR-REPORT.md').read_text()
    if max(seen.values()) != 1:
        ok = False
        msg.append('a pattern listed twice')
    res.append(('counts match the I-1 files (patterns per chapter, learn and returned, each once)', ok, f'{tot} patterns of {len(tiers)}; {msg}'))
    # years: every difference traces to an ERRATA correction
    yv, yi1 = years_of(D, D['codes']), years_of(D, D['codes_i1'])
    unexpl = [r['code'] for r in tiers if ' '.join(sorted(yi1.get(r['code'], ()))) != r['years']]
    changed = [r['code'] for r in tiers if ' '.join(sorted(yv.get(r['code'], ()))) != r['years']]
    res.append(('years match I-1, except where a vault correction applies', not unexpl,
                f'{len(changed)} patterns differ, all from {len(D["corrected"])} corrected questions; unexplained {len(unexpl)}'))
    # 3 sizes
    big = [(p.name, p.stat().st_size) for p in OUT.glob('CH*.md') if p.stat().st_size >= CH_CAP]
    ov = (OUT / 'PHYSICS-2027-OVERVIEW.md').stat().st_size
    res.append(('every file under its size cap', not big and ov < OV_CAP and len(list(OUT.glob('CH*.md'))) == 14,
                f'largest chapter {max(p.stat().st_size for p in OUT.glob("CH*.md")) / 1024:.1f} KB (cap 25 KB); overview {ov / 1024:.1f} KB (cap 10 KB); over: {big}'))
    # 4 fingerprints
    fp_bad = []
    for rel, h in run['inputs'].items():
        if sha(VAULT / rel) != h:
            fp_bad.append(rel)
    for rel, h in run['outputs'].items():
        if sha(I1 / rel) != h:
            fp_bad.append(rel)
    head = subprocess.run(['git', '-C', str(REPO), 'show', 'HEAD:outputs/instructor/PHY/INSTRUCTOR-RUN.json'],
                          capture_output=True).stdout
    same_run = hashlib.sha256(head).hexdigest() == sha(I1 / 'INSTRUCTOR-RUN.json')
    res.append(('INSTRUCTOR-RUN.json fingerprints unchanged', not fp_bad and same_run,
                f"{len(run['inputs']) + len(run['outputs'])} fingerprints, {len(fp_bad)} changed; RUN.json itself unchanged: {same_run}"))
    allok = True
    for name, ok, det in res:
        print(f"{'PASS' if ok else 'FAIL'} {name}: {det}")
        allok &= ok
    print('CHECK PASS' if allok else 'CHECK FAIL')
    return 0 if allok else 1


if __name__ == '__main__':
    sys.exit(build() if sys.argv[1:] == ['build'] else check())
