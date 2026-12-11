#!/usr/bin/env python3
"""phy_tr_prep.py  (Claude Code tool, B13 2026-12-11; R§11 rule 3)

Worksheet for a no-scheme unit TR-<pid> (R§10 "No scheme", PHY-09 §3.2).
It only locates: for every origin row of the paper that has no scoring line yet,
it prints the row as saved in the vault (stem, givens, options, figures, formulae),
its S6 code, and up to N rows of the same code that carry PRINTED lines, with those
lines. It writes no value into any row.

usage: phy_tr_prep.py --pid <paper_id> [--k 3] --out <PREP.md>
"""
import argparse, sys
sys.path.insert(0, '/home/claude')
import pyqkit as K

V = '/home/claude/vault'

def num(x):
    try:
        return float(x)
    except Exception:
        return None

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--pid', required=True)
    ap.add_argument('--k', type=int, default=3)
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    inst = K.table(V, 'l1/INSTANCES.csv')
    st = K.table(V, 'l1/STEP-AWARDS.csv')
    fig = K.table(V, 'l1/FIGURES.csv')
    fo = K.table(V, 'l1/FORMULAE.csv')
    canon, _ = K.canon_map(V)
    reg = {r['code']: r for r in K.table(V, 'j/REGISTRY.csv')}
    cls = {r['instance_id']: canon(r['code']) for r in K.table(V, 'j/CLASSIFY.csv') if r['code']}
    byid = {r['instance_id']: r for r in inst}
    lines = {}
    for s in st:
        lines.setdefault(s['instance_id'], []).append(s)
    for L in lines.values():
        L.sort(key=lambda s: int(s['step_no'] or 0))
    printed_by_code = {}
    for i, L in lines.items():
        if all(s['provenance'] == 'PRINTED' for s in L) and i in cls:
            printed_by_code.setdefault(cls[i], []).append(i)
    figs, fos = {}, {}
    for f in fig:
        figs.setdefault(f['instance_id'], []).append(f)
    for f in fo:
        fos.setdefault(f['instance_id'], []).append(f)

    nparts = {}
    for r in inst:
        if r['paper_id'] == a.pid:
            k = (r['q_no'], r['side'])
            nparts[k] = nparts.get(k, 0) + 1

    def marks_of(r):
        # B13: a part with no printed marks has no known share (Q-252)
        if num(r['marks_part']) is not None:
            return num(r['marks_part'])
        return num(r['q_marks_printed']) if nparts.get((r['q_no'], r['side']), 1) == 1 else None

    need = [r for r in inst if r['paper_id'] == a.pid and r['rel'] == 'origin'
            and r['instance_id'] not in lines and r.get('vi_alt') != 'y']
    series = a.pid[:-1]
    out = [f'# TR-{a.pid} worksheet (phy_tr_prep.py, located {len(need)} origin rows without lines)', '',
           'Every row below needs scoring lines. Candidates are rows of the same S6 code whose lines are all PRINTED,',
           'ranked: printed total equal to this row\'s marks, same q_type, same q_no in the same series, newest year.', '']
    for r in need:
        iid = r['instance_id']
        m = marks_of(r)
        code = cls.get(iid, '')
        g = reg.get(code, {})
        ms = f'marks {m:g}' if m is not None else f'marks of this part not printed (question {r["q_marks_printed"]}): split it'
        out.append(f'## {iid}  · q_no {r["q_no"]} part {r["part"] or "-"} · section {r["section"]} · {r["q_type"]} · {ms}')
        out.append(f'- code {code or "NONE"}: {g.get("name","")} | skeleton: {g.get("skeleton","")}')
        for f in ('command_verb', 'choice_pair_id', 'case_id', 'givens', 'unknown', 'options', 'stem'):
            if r.get(f):
                out.append(f'- {f}: {r[f]}')
        for f in figs.get(iid, []):
            out.append(f'- FIGURE {f["figure_id"]} {f["fig_type"]} {f["printed_or_demanded"]}: {f["description"]} | values: {f["values"]} | labels: {f["labels_required"]}')
        for f in fos.get(iid, []):
            out.append(f'- FORMULA {f["formula_id"]} {f["role"]}: {f["formula"]} | units {f["units"]} | source {f["source"]}')
        if r.get('note'):
            out.append(f'- note: {r["note"][:300]}')
        cands = []
        if r['q_type'] in ('MCQ', 'AR'):
            out.append('- MCQ or assertion-reason: one INFERRED key line (a printed key of another question decides nothing here)')
            out.append('')
            continue
        for c in printed_by_code.get(code, []):
            cr = byid.get(c)
            if not cr:
                continue
            tot = sum(num(s['marks']) or 0 for s in lines[c])
            score = (m is not None and tot == m, cr['q_type'] == r['q_type'],
                     cr['paper_id'].startswith(series) and cr['q_no'] == r['q_no'], cr['year'])
            cands.append((score, c, tot))
        cands.sort(reverse=True)
        if not cands:
            out.append('- candidates: none (no PRINTED line of this code): INFERRED')
        for score, c, tot in cands[:a.k]:
            cr = byid[c]
            out.append(f'- candidate {c} ({cr["q_type"]}, printed total {tot:g}{", SAME MARKS" if score[0] else ""}): {cr["stem"][:260]}')
            for s in lines[c]:
                alt = f' || alt: {s["alt_accepted"][:160]}' if s['alt_accepted'] else ''
                out.append(f'    - {s["award_id"]} [{s["step_kind"]}, {s["marks"]}, mand {s["mandatory"]}] {s["step_text"][:240]}{alt}')
        out.append('')
    with open(a.out, 'w') as fh:
        fh.write('\n'.join(out) + '\n')
    print(f'TR-{a.pid}: located {len(need)} origin rows without lines; worksheet {a.out}')

if __name__ == '__main__':
    main()
