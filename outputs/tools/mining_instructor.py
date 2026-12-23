#!/usr/bin/env python3
"""mining_instructor.py - the Mining Instructor's tool (MINING-INSTRUCTOR.md). One file for Physics, Chemistry
and Maths: the subject is read from the vault's codes (PH-, CH-, MA-). Standard library only. Read-only on the
vault: it never writes l1/, j/, STATE.json or PROGRESS.md. Every number it prints or writes is computed here.

Commands
  gate     [--preview]          refuses (exit 3) unless every board year in the vault is closed; --preview stamps it
  analyse  [--preview]          calibrate on past years, tier every pattern, map the 2027 paper -> --out folder
  check                         the one thorough check: recompute everything, compare byte for byte, audit the rules
  show     CODE [CODE ...]      one pattern's evidence: every board appearance, with marks and difficulty

Paths: --vault /home/claude/vault, --out /mnt/user-data/outputs/instructor/<SUBJECT> (the project's outputs/).
Edition 2026-12-01 (first edition; tested on the Physics vault B12, 6,978 rows).
Edition 2026-12-14: tables are read through the kit's pyqkit.table when it is present, so ERRATA apply (a raw read
missed every code fix of a year not yet closed: found by the Maths teacher edition's recount, B05).
Physics copy 2026-12-23: the corrected edition, unchanged in what it computes; the root file is her upload and stays.
"""
import argparse, collections, csv, datetime as dt, hashlib, io, itertools, json, os, random, re, statistics, sys

EDITION = "2026-12-14"
BOARD = ("MAIN", "T1", "T2")             # board papers: what a prediction is about
SEEN = BOARD + ("COMPT",)                # every paper that counts as "asked before"
SUBJECTS = {"PH": "Physics (042)", "CH": "Chemistry (043)", "MA": "Mathematics (041)"}
WEIGHTS_GRID = (0.0, 0.5, 1.0, 2.0)
FEATURES = ("frac", "last", "sqp", "spread", "fam")
BUDGET = 0.40                            # the baselines' fallback budget: share of candidate patterns studied
BUDGETS = (0.2, 0.4, 0.6)                # calibration: weights that cover the most marks, averaged over these budgets
RETURN_SHARE = 0.05                      # Return: lowest-chance patterns that held at most this share of marks
BAND = {"E": "Easy", "M": "Medium", "H": "Hard"}
BAND_FACTOR = {"Easy": 1.0, "Medium": 1.25, "Hard": 1.5}
GUARD = "TOOL OUTPUT - regenerate with mining_instructor.py analyse; never edit by hand"


# ---------------------------------------------------------------------------------------------- loading
_KIT = []


def _kit():
    """The kit's own table reader (pyqkit.table), which applies the vault's ERRATA rows. Until a year is closed its
    corrections live only as ERRATA rows, so a raw read of l1/ or j/ would miss every fix (edition 2026-12-14)."""
    if not _KIT:
        K = None
        for d in ("/home/claude", os.path.dirname(os.path.abspath(__file__))):
            if os.path.exists(os.path.join(d, "pyqkit.py")):
                sys.path.insert(0, d)
                try:
                    import pyqkit as K  # noqa: E402
                except Exception:
                    K = None
                break
        _KIT.append(K)
    return _KIT[0]


def table(v, rel):
    p = os.path.join(v, rel)
    if not os.path.exists(p):
        return []
    K = _kit()
    if K is not None and rel != "l1/ERRATA.csv":
        return [dict(r) for r in K.table(v, rel)]
    with open(p, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def sha_file(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest() if os.path.exists(p) else ""


INPUTS = ("l1/INSTANCES.csv", "j/CLASSIFY.csv", "j/REGISTRY.csv", "j/SYLLABUS.csv", "l1/STEP-AWARDS.csv",
          "l1/BLUEPRINTS.csv", "l1/ERRATA.csv")              # STATE.json is left out: every gate checkpoint rewrites its time stamp


def yint(s):
    try:
        return int(str(s)[:4])
    except (TypeError, ValueError):
        return None


def fnum(s):
    try:
        return float(s)
    except (TypeError, ValueError):
        return None


def load(v):
    I, C, R = table(v, "l1/INSTANCES.csv"), table(v, "j/CLASSIFY.csv"), table(v, "j/REGISTRY.csv")
    if not I or not R:
        sys.exit(f"FAIL: no vault tables under {v} (run the setup first)")
    reg = {r["code"]: r for r in R}

    def canon(c):
        seen = set()
        while c in reg and reg[c]["status"] == "ALIAS" and reg[c].get("alias_of") and c not in seen:
            seen.add(c)
            c = reg[c]["alias_of"]
        return c
    cls = {r["instance_id"]: r for r in C if r.get("code")}
    steps = collections.Counter(r["instance_id"] for r in table(v, "l1/STEP-AWARDS.csv"))
    syl = {r["topic_id"]: r for r in table(v, "j/SYLLABUS.csv")}
    nparts = collections.Counter((r["paper_id"], r["q_no"], r.get("side", "")) for r in I)
    rows = []
    for r in I:
        c = cls.get(r["instance_id"])
        if not c:
            continue
        code = canon(c["code"])
        g = reg.get(code, {})
        if g.get("status") != "VERIFIED":
            continue
        y = yint(r["year"])
        if y is None:
            continue
        qm = fnum(r.get("q_marks_printed"))
        pm = fnum(r.get("marks_part"))
        if pm is None and qm is not None:
            pm = qm / max(1, nparts[(r["paper_id"], r["q_no"], r.get("side", ""))])
        rows.append({"id": r["instance_id"], "code": code, "fam": (g.get("family") or c.get("family", "")).strip(),
                     "year": y, "exam": r["exam"], "paper": r["paper_id"], "q": r["q_no"], "side": r.get("side", ""),
                     "section": r.get("section", ""), "chapter": r.get("chapter", "") or g.get("chapter", ""),
                     "q_type": r.get("q_type", ""), "rel": r.get("rel", ""), "status": r.get("syllabus_status", ""),
                     "pm": pm, "qm": qm, "diff": c.get("difficulty", ""), "cog": c.get("cog_level", ""),
                     "steps": steps.get(r["instance_id"], 0), "stem": r.get("stem", ""), "case": r.get("case_id", "")})
    prefixes = collections.Counter(x["code"][:2] for x in rows)
    subj = prefixes.most_common(1)[0][0] if prefixes else "??"
    state = json.load(open(os.path.join(v, "STATE.json"))) if os.path.exists(os.path.join(v, "STATE.json")) else {}
    return {"rows": rows, "reg": reg, "syl": syl, "bp": table(v, "l1/BLUEPRINTS.csv"), "state": state,
            "subject": subj, "canon": canon}


# ---------------------------------------------------------------------------------------------- features
def board_years(D):
    return sorted({x["year"] for x in D["rows"] if x["exam"] in BOARD})


def features(D, train_years, target, level="code"):
    """Per pattern (or family): presence over training years, eligibility, last year, sample paper, spread."""
    key = "code" if level == "code" else "fam"
    tr = [x for x in D["rows"] if x["year"] in train_years and x["exam"] in SEEN]
    board = [x for x in tr if x["exam"] in BOARD]
    ch_years = collections.defaultdict(set)
    papers_y = collections.defaultdict(set)
    for x in board:
        ch_years[x["chapter"]].add(x["year"])
        papers_y[x["year"]].add(x["paper"])
    years = collections.defaultdict(set)
    chap = {}
    papers = collections.defaultdict(lambda: collections.defaultdict(set))
    for x in tr:
        k = x[key]
        if not k:
            continue
        years[k].add(x["year"])
        chap.setdefault(k, x["chapter"])
        if x["exam"] in BOARD:
            papers[k][x["year"]].add(x["paper"])
    sqp = {x[key] for x in D["rows"] if x["year"] == target and x["exam"] == "SQP" and x[key]}
    for k in sqp:
        chap.setdefault(k, next((x["chapter"] for x in D["rows"] if x[key] == k), ""))
    fam_frac = {}
    if level == "code":
        ff = features(D, train_years, target, "fam")
        fam_frac = {k: v["frac"] for k, v in ff.items()}
    famof = {}
    for x in D["rows"]:
        famof.setdefault(x["code"], x["fam"])
    out = {}
    for k in set(years) | sqp:
        elig = sorted(y for y in train_years if y in ch_years.get(chap.get(k, ""), set()))
        ys = sorted(years.get(k, set()))
        frac = len([y for y in ys if y in elig]) / len(elig) if elig else 0.0
        by = [y for y in ys if papers[k].get(y)]
        spread = statistics.mean(len(papers[k][y]) / max(1, len(papers_y[y])) for y in by) if by else 0.0
        out[k] = {"years": ys, "n_years": len(ys), "eligible": len(elig), "frac": frac,
                  "last": 1.0 if (target - 1) in ys else 0.0, "sqp": 1.0 if k in sqp else 0.0, "spread": spread,
                  "fam": fam_frac.get(famof.get(k, ""), 0.0) if level == "code" else frac}
    return out


def score(f, w):
    return sum(w[i] * f[n] for i, n in enumerate(FEATURES))


def target_marks(D, target, level="code"):
    """Marks of the target year's board papers, by pattern: each question's printed marks split over its parts."""
    key = "code" if level == "code" else "fam"
    t = [x for x in D["rows"] if x["year"] == target and x["exam"] in BOARD and x["rel"] != "shuffle"]
    byq = collections.defaultdict(list)
    for x in t:
        byq[(x["paper"], x["q"], x["side"])].append(x)
    m = collections.Counter()
    total = 0.0
    for parts in byq.values():
        qm = next((p["qm"] for p in parts if p["qm"]), None)
        if not qm:
            continue
        total += qm
        for p in parts:
            m[p[key]] += qm / len(parts)
    asked = {x[key] for x in D["rows"] if x["year"] == target and x["exam"] in BOARD}
    return m, total, asked


def coverage(ranked, k, m, total):
    s = set(ranked[:k])
    return sum(v for c, v in m.items() if c in s) / total if total else 0.0


# ---------------------------------------------------------------------------------------------- calibration
def backtest_targets(D):
    ys = board_years(D)
    return [y for y in ys if len([z for z in ys if z < y]) >= 2]


def calibrate(D):
    targets = backtest_targets(D)
    cal = {"targets": targets, "weights": None, "label": "", "deciles": [], "baselines": [], "fam_deciles": [],
           "fam_baselines": []}
    data = []
    for t in targets:
        tr = [y for y in board_years(D) if y < t]
        F = features(D, tr, t)
        m, total, asked = target_marks(D, t)
        data.append((t, F, m, total, asked))
    if not data:
        cal["weights"] = (1.0, 0.5, 0.5, 0.5, 0.5)
        cal["label"] = "uncalibrated (fewer than two earlier board years for any target)"
        return cal, data
    best = None
    for w in itertools.product(WEIGHTS_GRID, repeat=len(FEATURES)):
        if not any(w):
            continue
        cs = []
        for t, F, m, total, asked in data:
            ranked = sorted(F, key=lambda c: (-score(F[c], w), c))
            cs += [coverage(ranked, max(1, round(b * len(ranked))), m, total) for b in BUDGETS]
        mean = statistics.mean(cs)
        if best is None or mean > best[0] + 1e-12:
            best = (mean, w, cs)
    cal["weights"] = best[1]
    cal["label"] = "backtested on " + ", ".join(map(str, targets))
    cal["budget_cov"] = best[2]
    # deciles of score, pooled over targets -> hit rate and share of target marks
    pooled = []
    for t, F, m, total, asked in data:
        for c, f in F.items():
            pooled.append((score(f, cal["weights"]), c in asked, m.get(c, 0.0) / total if total else 0.0, t, c))
    cal["deciles"] = decile_table(pooled, len(data))
    # family level: same weights on family features (fam feature = its own frac)
    fp = []
    for t in targets:
        tr = [y for y in board_years(D) if y < t]
        FF = features(D, tr, t, "fam")
        mf, total, asked = target_marks(D, t, "fam")
        for c, f in FF.items():
            fp.append((score(f, cal["weights"]), c in asked, mf.get(c, 0.0) / total if total else 0.0, t, c))
    cal["fam_deciles"] = decile_table(fp, len(targets))
    # baselines at equal budget (P§16): the same number of patterns (or families) as the baseline set
    for t in targets:
        tr = [y for y in board_years(D) if y < t]
        for level, key in (("code", "baselines"), ("fam", "fam_baselines")):
            F = features(D, tr, t, level)
            m, total, asked = target_marks(D, t, level)
            cal.setdefault(key, []).append((t, baseline_rows(F, m, total, cal["weights"], t)))
    cal["beats_all"] = all(inst > base + 1e-12 for _, rows in cal["baselines"] for _, _, base, inst in rows)
    cal["fam_beats_all"] = all(inst > base + 1e-12 for _, rows in cal["fam_baselines"] for _, _, base, inst in rows)
    return cal, data


def baseline_rows(F, m, total, w, t):
    rnd = random.Random(42)
    ranked = sorted(F, key=lambda c: (-score(F[c], w), c))
    rows = []
    last = sorted(c for c, f in F.items() if f["last"])
    sq = sorted(c for c, f in F.items() if f["sqp"])
    kit = sorted(F, key=lambda c: (-kit_score(F[c], t), c))
    for name, sset in (("last year only", last), ("sample paper only", sq)):
        if sset:
            rows.append((name, len(sset), coverage(sset, len(sset), m, total), coverage(ranked, len(sset), m, total)))
    k = max(1, round(BUDGET * len(ranked)))
    rows.append(("kit default score", k, coverage(kit, k, m, total), coverage(ranked, k, m, total)))
    pool, sims = sorted(F), []
    for _ in range(100):
        rnd.shuffle(pool)
        sims.append(coverage(pool, k, m, total))
    rows.append(("random x100 (mean)", k, statistics.mean(sims), coverage(ranked, k, m, total)))
    return rows


def kit_score(f, target):
    """The kit's default (P§15.2), rebuilt from the same features for comparison: recency ~ presence, due ~ not last."""
    rec = f["frac"]
    due = 0.0 if f["last"] else 1.0
    return 0.5 * rec + 0.2 * due / 2 + 0.2 * f["sqp"] + 0.1 * f["spread"]


def decile_table(pooled, n_targets):
    if not pooled:
        return []
    pooled.sort(key=lambda p: (p[0], p[3], p[4]))           # ties broken by year and code: reproducible
    n = len(pooled)
    out = []
    for d in range(10):
        part = pooled[d * n // 10:(d + 1) * n // 10]
        if not part:
            continue
        out.append({"decile": d + 1, "lo": part[0][0], "hi": part[-1][0], "n": len(part),
                    "hit": sum(p[1] for p in part) / len(part), "share": sum(p[2] for p in part) / max(1, n_targets)})
    return out


def chance_of(s, deciles):
    if not deciles:
        return None
    for d in deciles:
        if s <= d["hi"]:
            return d["hit"]
    return deciles[-1]["hit"]


def decile_of(s, deciles):
    for d in deciles:
        if s <= d["hi"]:
            return d["decile"]
    return deciles[-1]["decile"] if deciles else 0


def return_deciles(deciles):
    """The lowest-chance deciles whose combined share of the backtest targets' marks stays within RETURN_SHARE."""
    out, cum = set(), 0.0
    for d in sorted(deciles, key=lambda d: d["hit"]):
        if cum + d["share"] > RETURN_SHARE + 1e-12:
            break
        cum += d["share"]
        out.add(d["decile"])
    return out, cum


# ---------------------------------------------------------------------------------------------- the 2027 picture
def analyse(D, preview):
    ys = board_years(D)
    target = (max(ys) + 1) if ys else 2027
    cal, data = calibrate(D)
    w = cal["weights"]
    F = features(D, ys, target)
    FF = features(D, ys, target, "fam")
    rdec, rshare = return_deciles(cal["deciles"])
    reg, syl = D["reg"], D["syl"]
    ev = collections.defaultdict(list)
    for x in D["rows"]:
        if x["exam"] in BOARD + ("SQP",):
            ev[x["code"]].append(x)
    tiers = []
    for c in sorted(F):
        g = reg.get(c, {})
        f = F[c]
        s = score(f, w)
        ch = chance_of(s, cal["deciles"])
        dec = decile_of(s, cal["deciles"])
        b = [x for x in ev[c] if x["exam"] in BOARD]
        marks = [x["pm"] for x in b if x["pm"]] or [x["pm"] for x in ev[c] if x["pm"]]
        typ = statistics.median(marks) if marks else 0.0
        judged = collections.Counter(x["diff"] for x in ev[c] if x["diff"] in BAND)
        band = BAND[max(judged, key=lambda k: (judged[k], "EMH".index(k)))] if judged else "Medium"
        effort = statistics.mean((x["pm"] or 1) + 0.25 * x["steps"] + {"ANL": 1, "EVA": 1, "CRE": 1, "APP": 0.5}
                                 .get(x["cog"], 0) for x in ev[c]) if ev[c] else 0.0
        st = collections.Counter(x["status"] for x in ev[c])
        sy = syl.get(g.get("topic_id", ""), {})
        deleted = sy.get("status") in ("DELETED", "VERIFY-DEL") or st.get("DELETED") or st.get("VERIFY-DEL")
        lim = (sy.get("limitation") or "").lower()
        limited = ("no derivation" in lim and g.get("q_type") == "DRV") or \
                  ("qualitative" in lim and g.get("q_type") == "NUM")
        n = f["n_years"]
        elig = f["eligible"]
        if n == 0:
            freq = "Sample paper only"
        elif elig and n >= elig:
            freq = "Every year"
        elif elig and n / elig >= 0.6:
            freq = "Most years"
        elif n >= 2:
            freq = "Some years"
        else:
            freq = "Once"
        if deleted:
            kr, why = "Return", "topic deleted or under deletion check"
        elif limited:
            kr, why = "Return", "syllabus limitation blocks this form"
        elif dec in rdec:
            kr, why = "Return", f"lowest-chance group (decile {dec})"
        elif ch is not None and ch >= 0.5:
            kr, why = "Keep - Core", ""
        elif ch is not None and ch >= 0.25:
            kr, why = "Keep - Likely", ""
        else:
            kr, why = "Keep - Possible", ""
        exp = (ch or 0.0) * typ
        tiers.append({"code": c, "family": g.get("family", ""), "chapter": g.get("chapter", "") or
                      (ev[c][0]["chapter"] if ev[c] else ""), "q_type": g.get("q_type", ""), "name": g.get("name", ""),
                      "asks_you_to": g.get("asks_you_to", ""), "years": " ".join(map(str, f["years"])),
                      "n_years": n, "eligible_years": elig, "frequency": freq, "in_last_year": int(f["last"]),
                      "in_2027_sample_paper": int(f["sqp"]), "spread": f"{f['spread']:.2f}",
                      "family_presence": f"{f['fam']:.2f}", "score": f"{s:.3f}", "decile": dec,
                      "chance": "" if ch is None else f"{ch:.2f}", "typical_marks": (f"{typ:.2f}".rstrip("0").rstrip(".") or "0"),
                      "expected_marks": f"{exp:.2f}", "difficulty": band, "effort": f"{effort:.2f}",
                      "priority": f"{exp / BAND_FACTOR[band]:.3f}", "keep_return": kr, "reason": why,
                      "board_appearances": len({(x['paper'], x['q'], x['side']) for x in b})})
    order = {"Keep - Core": 0, "Keep - Likely": 1, "Keep - Possible": 2, "Return": 3}
    tiers.sort(key=lambda r: (order[r["keep_return"]], -float(r["priority"]), r["code"]))
    for i, r in enumerate(tiers, 1):
        r["rank"] = i
    fams = []
    for k in sorted(FF):
        f = FF[k]
        s = score(f, w)
        ch = chance_of(s, cal["fam_deciles"])
        codes = [t for t in tiers if t["family"] == k]
        fams.append({"family": k, "chapter": codes[0]["chapter"] if codes else "", "years": " ".join(map(str, f["years"])),
                     "n_years": f["n_years"], "eligible_years": f["eligible"],
                     "chance": "" if ch is None else f"{ch:.2f}", "patterns": len(codes),
                     "keep": sum(t["keep_return"].startswith("Keep") for t in codes),
                     "in_last_year": int(f["last"]), "in_2027_sample_paper": int(f["sqp"])})
    fams.sort(key=lambda r: (-float(r["chance"] or 0), r["family"]))
    return {"target": target, "years": ys, "cal": cal, "data": data, "tiers": tiers, "fams": fams,
            "rdec": sorted(rdec), "rshare": rshare, "preview": preview}


def evidence_tables(D, A):
    """The facts the instructor works from: tier hit rates, recency, sample-paper signal, older years, efficiency."""
    ys = A["years"]
    out = {"tier": [], "recency": [], "sqp": [], "discovery": [], "efficiency": []}
    for t in A["cal"]["targets"]:
        tr = [y for y in ys if y < t]
        for level in ("code", "fam"):
            F = features(D, tr, t, level)
            m, total, asked = target_marks(D, t, level)
            for n in range(1, len(tr) + 1):
                grp = [c for c, f in F.items() if f["n_years"] == n]
                if grp:
                    out["tier"].append((t, level, n, len(tr), sum(c in asked for c in grp), len(grp)))
            if level == "code":
                for n in range(1, len(tr) + 1):
                    a = [c for c, f in F.items() if f["n_years"] == n and f["last"]]
                    b = [c for c, f in F.items() if f["n_years"] == n and not f["last"]]
                    out["recency"].append((t, n, sum(c in asked for c in a), len(a), sum(c in asked for c in b), len(b)))
                prior = {c for c, f in F.items() if f["n_years"]}
                sq = {c for c, f in F.items() if f["sqp"]}
                new, old = sq - prior, sq & prior
                out["sqp"].append((t, len(new), len(new & asked), len(old), len(old & asked)))
                for k in range(1, len(tr) + 1):
                    use = tr[-k:]
                    seen = {x["code"] for x in D["rows"] if x["year"] in use and x["exam"] in SEEN}
                    fseen = {x["fam"] for x in D["rows"] if x["year"] in use and x["exam"] in SEEN}
                    mf, totf, _ = target_marks(D, t, "fam")
                    out["discovery"].append((t, k, "+".join(map(str, use)),
                                             sum(v for c, v in m.items() if c in seen) / total if total else 0,
                                             sum(v for c, v in mf.items() if c in fseen) / totf if totf else 0))
                ranked = sorted(F, key=lambda c: (-score(F[c], A["cal"]["weights"]), c))
                for share in (0.2, 0.4, 0.6, 0.8, 1.0):
                    k = max(1, round(share * len(ranked)))
                    out["efficiency"].append((t, share, k, coverage(ranked, k, m, total)))
    return out


def yearly_tweaks(D):
    bp = D["bp"]
    first = {}
    for r in sorted(bp, key=lambda r: r["paper_id"]):
        if r["exam"] in BOARD + ("SQP",):
            first.setdefault((yint(r["year"]), r["exam"]), r)
    mix = collections.defaultdict(collections.Counter)
    for x in D["rows"]:
        if x["exam"] in BOARD and x["rel"] != "shuffle":
            mix[x["year"]][x["q_type"]] += 1
            if x["case"]:
                mix[x["year"]]["(case part)"] += 1
    return first, mix


def verbatim_repeats(D):
    g = collections.defaultdict(list)
    for x in D["rows"]:
        if x["exam"] in SEEN and x["rel"] != "shuffle":
            k = re.sub(r"[^a-z0-9]+", " ", (x["stem"] or "").lower()).strip()
            if len(k) >= 30:
                g[k].append(x)
    out = []
    for k, xs in g.items():
        yrs = sorted({x["year"] for x in xs})
        if len(yrs) >= 2:
            out.append((xs[0]["code"], yrs, len(xs), xs[0]["stem"]))
    out.sort(key=lambda r: (-len(r[1]), r[0]))
    return out


# ---------------------------------------------------------------------------------------------- writing
def pct(x):
    return f"{100 * x:.0f}%"


def md_table(head, rows):
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for r in rows:
        out.append("| " + " | ".join(str(c).replace("|", "/").replace("\n", " ") for c in r) + " |")
    return "\n".join(out) + "\n"


def write_outputs(D, A, out):
    os.makedirs(os.path.join(out, "chapters"), exist_ok=True)
    subj = SUBJECTS.get(D["subject"], D["subject"])
    st = D["state"]
    stamp = (f"{subj} · vault batch B{int(st.get('batch', 0)):02d} · board years {', '.join(map(str, A['years']))} · "
             f"years closed: {', '.join(map(str, st.get('years_closed') or [])) or 'none'}"
             + (" · PREVIEW (not every year is closed)" if A["preview"] else ""))
    cal = A["cal"]
    files = {}
    # tiers and families
    cols = list(A["tiers"][0].keys()) if A["tiers"] else []
    buf = io.StringIO()
    wr = csv.DictWriter(buf, fieldnames=cols, lineterminator="\n")
    wr.writeheader()
    wr.writerows(A["tiers"])
    files["INSTRUCTOR-TIERS.csv"] = buf.getvalue()
    buf = io.StringIO()
    wr = csv.DictWriter(buf, fieldnames=list(A["fams"][0].keys()) if A["fams"] else ["family"], lineterminator="\n")
    wr.writeheader()
    wr.writerows(A["fams"])
    files["INSTRUCTOR-FAMILIES.csv"] = buf.getvalue()
    E = evidence_tables(D, A)
    # calibration file
    L = [f"# Instructor calibration · {stamp}", f"_{GUARD}_", "",
         f"Weights chosen ({cal['label']}): " + ", ".join(f"{n} {v:g}" for n, v in zip(FEATURES, cal["weights"])),
         "frac = share of eligible earlier years it was asked in; last = asked the year before; sqp = in that "
         "session's sample paper; spread = share of that year's board papers carrying it; fam = its skill "
         "family's frac.", ""]
    if cal["deciles"]:
        L += ["## Chance by score group (pooled over the backtest years)", "",
              md_table(["group", "patterns", "came back", "share of marks it held"],
                       [(d["decile"], d["n"], pct(d["hit"]), pct(d["share"])) for d in cal["deciles"]]),
              f"Return groups: {', '.join(map(str, A['rdec'])) or 'none'} (together {pct(A['rshare'])} of the "
              f"backtest years' marks; the limit is {pct(RETURN_SHARE)}).", ""]
    if cal["baselines"]:
        L += ["## Against the baselines (same number of patterns studied)", ""]
        for t, rows in cal["baselines"]:
            L += [f"Predicting {t}:", md_table(["baseline", "patterns", "baseline covers", "instructor covers"],
                                               [(n, k, pct(b), pct(i)) for n, k, b, i in rows])]
        L += [("Patterns - trust: the instructor beat every baseline in every backtest year." if cal["beats_all"] else
               "Patterns - trust NOT claimed: at least one baseline matched or beat the instructor in a backtest year."), ""]
        L += ["## Skill families against the baselines (same number of families studied)", ""]
        for t, rows in cal["fam_baselines"]:
            L += [f"Predicting {t}:", md_table(["baseline", "families", "baseline covers", "instructor covers"],
                                               [(n, k, pct(b), pct(i)) for n, k, b, i in rows])]
        L += [("Families - trust: the instructor beat every baseline in every backtest year." if cal["fam_beats_all"] else
               "Families - trust NOT claimed: at least one baseline matched or beat the instructor in a backtest year."), ""]
    L += ["## How often a pattern came back, by how many earlier years it was asked in", "",
          md_table(["predicting", "level", "asked in", "came back"],
                   [(t, "pattern" if lv == "code" else "family", f"{n} of {k} years", f"{h}/{g} = {pct(h / g)}")
                    for t, lv, n, k, h, g in E["tier"]]),
          "## Asked last year, or not", "",
          md_table(["predicting", "asked in", "incl. last year", "not last year"],
                   [(t, f"{n} yrs", f"{a}/{na} = {pct(a / na)}" if na else "-", f"{b}/{nb} = {pct(b / nb)}" if nb else "-")
                    for t, n, a, na, b, nb in E["recency"]]),
          "## The sample paper as a signal", "",
          md_table(["predicting", "sample-paper patterns never on a board paper", "asked that year",
                    "sample-paper patterns seen before", "asked that year"],
                   [(t, n, f"{h} ({pct(h / n)})" if n else "-", o, f"{ho} ({pct(ho / o)})" if o else "-")
                    for t, n, h, o, ho in E["sqp"]]),
          "## What each older year adds (share of the target's marks already seen)", "",
          md_table(["predicting", "earlier years used", "patterns seen", "families seen"],
                   [(t, u, pct(a), pct(f)) for t, k, u, a, f in E["discovery"]]),
          "## Study efficiency: the top share of patterns, ranked on earlier years only", "",
          md_table(["predicting", "top share", "patterns", "marks covered"],
                   [(t, pct(s), k, pct(c)) for t, s, k, c in E["efficiency"]])]
    files["INSTRUCTOR-CALIBRATION.md"] = "\n".join(L)
    # 2027 map
    files["INSTRUCTOR-2027-MAP.md"] = paper_map(D, A, stamp)
    # chapter pages
    by_ch = collections.defaultdict(list)
    for t in A["tiers"]:
        by_ch[t["chapter"]].append(t)
    for ch, ts in sorted(by_ch.items()):
        keep = [t for t in ts if t["keep_return"].startswith("Keep")]
        ret = [t for t in ts if t["keep_return"] == "Return"]
        P = [f"# Chapter {ch} · {stamp}", f"_{GUARD}_", "",
             f"Keep {len(keep)} · Return {len(ret)} · chance {cal['label']}", "",
             "## Keep, in learning order", "",
             md_table(["#", "pattern", "asks you to", "asked", "chance", "marks", "difficulty", "tier"],
                      [(t["rank"], f"{t['code']} {t['name']}", t["asks_you_to"], t["frequency"] + f" ({t['years']})",
                        pct(float(t["chance"])) if t["chance"] else "-", t["typical_marks"], t["difficulty"],
                        t["keep_return"][7:]) for t in keep]),
             "## Return (kept in the vault, not studied first)", "",
             md_table(["pattern", "asked", "why"], [(f"{t['code']} {t['name']}", t["years"] or "sample paper",
                                                    t["reason"]) for t in ret])]
        files[f"chapters/CH{ch}.md"] = "\n".join(P)
    files["INSTRUCTOR-REPORT.md"] = report(D, A, E, stamp)
    run = {"edition": EDITION, "subject": D["subject"], "target": A["target"], "preview": A["preview"],
           "inputs": {k: sha_file(os.path.join(ARGS.vault, k)) for k in INPUTS},
           "outputs": {k: hashlib.sha256(v.encode("utf-8")).hexdigest() for k, v in sorted(files.items())}}
    files["INSTRUCTOR-RUN.json"] = json.dumps(run, indent=1, sort_keys=True)
    return files


def parse_sections(s):
    out = []
    for part in (s or "").split(";"):
        m = re.match(r"\s*([A-Z]+):(\d+)-(\d+):(\d+(?:\.\d+)?)", part)
        if m:
            out.append((m.group(1), int(m.group(2)), int(m.group(3)), float(m.group(4))))
    return out


def paper_map(D, A, stamp):
    t = A["target"]
    sq = [r for r in D["bp"] if r["exam"] == "SQP" and yint(r["year"]) == t]
    L = [f"# The {t} paper as the evidence predicts it · {stamp}", f"_{GUARD}_", "",
         f"This is the menu (which skills, in which section, at what marks), not the wording. Chance = how often "
         f"patterns with this score came back ({A['cal']['label']}).", ""]
    if not sq:
        return "\n".join(L + [f"No {t} sample-paper blueprint in the vault: the map waits for it (ASKED)."])
    bp = sq[0]
    secs = parse_sections(bp["sections"])
    total = sum((b - a + 1) * m for _, a, b, m in secs)
    L += [f"Blueprint ({bp['paper_id']}, {bp['bp_class']}): {bp['n_questions']} questions, {bp['total_marks']} marks; "
          f"sections {bp['sections']}; internal choice {bp['choice_rule']}. Section marks add up to {total:g}.", ""]
    cls_bp = {r["paper_id"]: r.get("bp_class", "") for r in D["bp"]}
    same = [x for x in D["rows"] if x["exam"] in BOARD and cls_bp.get(x["paper"]) == bp["bp_class"]]
    tiers = {r["code"]: r for r in A["tiers"]}
    for sec, a, b, m in secs:
        rows = [x for x in same if x["section"] == sec]
        qt = collections.Counter(x["q_type"] for x in rows if x["rel"] != "shuffle")
        tot = sum(qt.values()) or 1
        cand = sorted({x["code"] for x in rows if x["code"] in tiers and tiers[x["code"]]["keep_return"] != "Return"},
                      key=lambda c: (-float(tiers[c]["chance"] or 0), -float(tiers[c]["priority"]), c))
        n_q = b - a + 1
        L += [f"## Section {sec} · questions {a}-{b} · {n_q} x {m:g} marks", "",
              "Asks, in earlier papers of this blueprint: " + ", ".join(f"{k} {pct(v / tot)}" for k, v in qt.most_common(6)),
              "", md_table(["pattern", "chapter", "asked", "chance", "difficulty"],
                           [(f"{c} {tiers[c]['name']}", tiers[c]["chapter"], tiers[c]["years"],
                             pct(float(tiers[c]["chance"])) if tiers[c]["chance"] else "-", tiers[c]["difficulty"])
                            for c in cand[:min(12, 2 * n_q + 2)]])]
    groups = collections.OrderedDict()
    for s in D["syl"].values():
        if s.get("mark_group"):
            groups.setdefault((s["mark_group"], s.get("group_marks", "")), set()).add(
                f"{s.get('chapter', '')} {s.get('chapter_name', '')}".strip())
    if groups:
        L += ["## Marks by unit (the official syllabus, VERIFIED at Batch 0)", "",
              md_table(["group", "marks", "chapters"], [(g, mk, "; ".join(sorted(c))) for (g, mk), c in groups.items()])]
    return "\n".join(L)


def report(D, A, E, stamp):
    T = A["tiers"]
    cnt = collections.Counter(t["keep_return"] for t in T)
    freq = collections.Counter(t["frequency"] for t in T)
    band = collections.Counter(t["difficulty"] for t in T)
    cal = A["cal"]
    keep = [t for t in T if t["keep_return"].startswith("Keep")]
    L = [f"# Mining Instructor report · {stamp}", f"_{GUARD}_", "",
         "## The headline", ""]
    last_t = cal["targets"][-1] if cal["targets"] else None
    if last_t:
        disc = [d for d in E["discovery"] if d[0] == last_t]
        L.append(f"- Predicting {last_t} from the years before it: {pct(disc[-1][3])} of its marks were patterns already "
                 f"asked, and {pct(disc[-1][4])} came from skill families already asked "
                 f"({disc[-1][2]}).")
        if len(disc) >= 2:
            L.append(f"- The oldest of those years added {pct(disc[-1][3] - disc[-2][3])} of the marks on its own "
                     f"(with {len(disc) - 1} newer years: {pct(disc[-2][3])}).")
        eff = {round(s, 1): c for t, s, k, c in E["efficiency"] if t == last_t}
        L.append(f"- Studying the top 40% of patterns, ranked before {last_t}, covered {pct(eff.get(0.4, 0))} of "
                 f"{last_t}'s marks; the top 60%, {pct(eff.get(0.6, 0))}.")
    L += [f"- Chance figures are {cal['label']}. Ranking patterns: " +
          ("beat every baseline." if cal.get("beats_all") else "did NOT beat every baseline, so no trust is claimed for "
           "the pattern order beyond what the tables show.") + " Ranking skill families: " +
          ("beat every baseline." if cal.get("fam_beats_all") else "did NOT beat every baseline."), "",
          "## The sort", "",
          md_table(["", "patterns"], [(k, cnt[k]) for k in ("Keep - Core", "Keep - Likely", "Keep - Possible", "Return")]),
          md_table(["asked", "patterns"], sorted(freq.items(), key=lambda kv: ["Every year", "Most years", "Some years",
                                                                             "Once", "Sample paper only"].index(kv[0]))),
          md_table(["difficulty", "patterns"], [(k, band[k]) for k in ("Easy", "Medium", "Hard")]),
          f"Return holds the lowest-chance groups, which together held {pct(A['rshare'])} of the backtest years' marks, "
          "plus deleted topics and forms the syllabus blocks. Nothing is deleted from the vault.", "",
          "## Learn first (top 25 by expected marks per unit of difficulty)", "",
          md_table(["#", "pattern", "chapter", "asked", "chance", "marks", "difficulty"],
                   [(t["rank"], f"{t['code']} {t['name']}", t["chapter"], t["frequency"],
                     pct(float(t["chance"])) if t["chance"] else "-", t["typical_marks"], t["difficulty"])
                    for t in keep[:25]]),
          "## Most asked (every eligible year)", "",
          md_table(["pattern", "chapter", "years", "chance"],
                   [(f"{t['code']} {t['name']}", t["chapter"], t["years"], pct(float(t["chance"])) if t["chance"] else "-")
                    for t in sorted([t for t in T if t["frequency"] == "Every year"],
                                    key=lambda t: (-float(t["chance"] or 0), t["code"]))[:30]]),
          "## Hard and likely (learn with a worked example first)", "",
          md_table(["pattern", "chapter", "chance", "marks"],
                   [(f"{t['code']} {t['name']}", t["chapter"], pct(float(t["chance"])) if t["chance"] else "-",
                     t["typical_marks"]) for t in keep if t["difficulty"] == "Hard"][:20]),
          f"## Watch list: in the {A['target']} sample paper but never on a board paper", "",
          md_table(["pattern", "chapter", "chance"],
                   [(f"{t['code']} {t['name']}", t["chapter"], pct(float(t["chance"])) if t["chance"] else "-")
                    for t in T if t["frequency"] == "Sample paper only"]),
          "## Asked word for word in two or more years", ""]
    rep = verbatim_repeats(D)
    L.append(md_table(["pattern", "years", "copies", "stem"],
                      [(c, " ".join(map(str, y)), n, (s or "")[:110]) for c, y, n, s in rep[:40]]))
    first, mix = yearly_tweaks(D)
    L += ["## How CBSE changed the paper, year by year", "",
          md_table(["year", "exam", "questions", "marks", "sections", "choice", "blueprint"],
                   [(y, e, r["n_questions"], r["total_marks"], r["sections"], r["choice_rule"], r["bp_class"])
                    for (y, e), r in sorted(first.items())]),
          md_table(["year"] + [k for k, _ in collections.Counter(itertools.chain.from_iterable(
              m.elements() for m in mix.values())).most_common(9)],
              [[y] + [pct(mix[y][k] / max(1, sum(v for kk, v in mix[y].items() if kk != "(case part)")))
                      for k, _ in collections.Counter(itertools.chain.from_iterable(
                          m.elements() for m in mix.values())).most_common(9)] for y in sorted(mix)]),
          "(Each cell: share of that year's distinct board question-parts; a case part is also counted under its type.)"]
    return "\n".join(L)


# ---------------------------------------------------------------------------------------------- commands
MIN_YEARS = 3                            # a calibrated prediction needs three closed board years (two before a target)


def closed_ok(D):
    """Open board years, plus a note when fewer than MIN_YEARS are mined: either makes a run a PREVIEW."""
    closed = {yint(y) for y in (D["state"].get("years_closed") or [])}
    open_ = [y for y in board_years(D) if y not in closed]
    if len(board_years(D)) < MIN_YEARS:
        open_.append(f"(only {len(board_years(D))} board years mined; {MIN_YEARS} needed)")
    return open_


def cmd_gate(a):
    D = load(a.vault)
    open_ = closed_ok(D)
    if open_ and not a.preview:
        print(f"GATE FAIL: board years not closed: {', '.join(map(str, open_))}. The instructor starts when every "
              f"mined year is closed; `Instructor preview.` runs now, stamped PREVIEW.")
        sys.exit(3)
    print(f"GATE PASS{' (PREVIEW)' if open_ else ''}: {SUBJECTS.get(D['subject'], D['subject'])}, "
          f"{len(D['rows'])} classified rows, board years {', '.join(map(str, board_years(D)))}")


def build(a):
    D = load(a.vault)
    open_ = closed_ok(D)
    if open_ and not a.preview:
        print(f"GATE FAIL: board years not closed: {', '.join(map(str, open_))} (use --preview)")
        sys.exit(3)
    A = analyse(D, bool(open_))
    return D, A, write_outputs(D, A, a.out)


def cmd_analyse(a):
    D, A, files = build(a)
    for k, v in files.items():
        p = os.path.join(a.out, k)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "w", encoding="utf-8").write(v)
    c = collections.Counter(t["keep_return"] for t in A["tiers"])
    print(f"analyse: {len(A['tiers'])} patterns, {len(A['fams'])} families -> {a.out}")
    print(f"  {A['cal']['label']}; weights " + ", ".join(f"{n} {v:g}" for n, v in zip(FEATURES, A['cal']['weights'])))
    print("  " + " · ".join(f"{k} {c[k]}" for k in ("Keep - Core", "Keep - Likely", "Keep - Possible", "Return")))
    if not A["cal"]["targets"]:
        print("  baselines: no backtest possible yet (fewer than two earlier board years before any year)")
    else:
        print("  baselines: patterns " + ("all beaten" if A["cal"].get("beats_all") else "NOT all beaten") +
              "; families " + ("all beaten" if A["cal"].get("fam_beats_all") else "NOT all beaten") + " (see calibration)")


def numbers(text):
    """The numbers of a line, as the notes check compares them: codes, row ids and years are names, not numbers."""
    text = re.sub(r"\b\w+(?:-\w+)+\b", " ", text)
    return {n for n in re.findall(r"\d+(?:\.\d+)?", text) if not re.fullmatch(r"(19|20)\d\d", n)}


def cmd_check(a):
    ok = True

    def line(passed, text):
        nonlocal ok
        ok &= passed
        print(("PASS " if passed else "FAIL ") + text)
    runp = os.path.join(a.out, "INSTRUCTOR-RUN.json")
    if not os.path.exists(runp):
        print("FAIL no INSTRUCTOR-RUN.json: run analyse first")
        sys.exit(1)
    run = json.load(open(runp))
    a.preview = run.get("preview", False)
    now = {k: sha_file(os.path.join(a.vault, k)) for k in INPUTS}
    line(now == run["inputs"], "1 the vault is unchanged since analyse")
    D, A, files = build(a)
    disk = {k: hashlib.sha256(open(os.path.join(a.out, k), "rb").read()).hexdigest()
            if os.path.exists(os.path.join(a.out, k)) else "" for k in files if k != "INSTRUCTOR-RUN.json"}
    fresh = {k: hashlib.sha256(v.encode("utf-8")).hexdigest() for k, v in files.items() if k != "INSTRUCTOR-RUN.json"}
    bad = sorted(k for k in fresh if fresh[k] != disk.get(k))
    line(not bad, "2 every output reproduces byte for byte from the vault" + (f" (differs: {', '.join(bad[:5])})" if bad else ""))
    codes = [t["code"] for t in A["tiers"]]
    line(len(codes) == len(set(codes)), "3 every pattern appears exactly once in the tiers")
    st = {c: D["reg"].get(c, {}).get("status") for c in codes}
    line(all(v == "VERIFIED" for v in st.values()), "4 no DRAFT, ALIAS or SPLIT code is tiered or mapped")
    dele = [t["code"] for t in A["tiers"] if t["keep_return"].startswith("Keep") and
            D["syl"].get(D["reg"].get(t["code"], {}).get("topic_id", ""), {}).get("status") in ("DELETED", "VERIFY-DEL")]
    line(not dele, "5 no deleted or under-check topic is in Keep" + (f" ({', '.join(dele[:5])})" if dele else ""))
    line(all(t["reason"] for t in A["tiers"] if t["keep_return"] == "Return"), "6 every Return has its reason")
    line(A["rshare"] <= RETURN_SHARE + 1e-9, f"7 Return held at most {pct(RETURN_SHARE)} of the backtest marks ({pct(A['rshare'])})")
    sq = [r for r in D["bp"] if r["exam"] == "SQP" and yint(r["year"]) == A["target"]]
    if sq:
        secs = parse_sections(sq[0]["sections"])
        tot = sum((b - a_ + 1) * m for _, a_, b, m in secs)
        line(abs(tot - (fnum(sq[0]["total_marks"]) or -1)) < 1e-9 and sum(b - a_ + 1 for _, a_, b, _m in secs)
             == int(sq[0]["n_questions"] or -1), f"8 the {A['target']} map's sections add up to the blueprint "
             f"({tot:g} marks)")
    else:
        line(True, f"8 no {A['target']} blueprint yet: the map says ASKED")
    lab = A["cal"]["label"]
    line(bool(lab) and all(("chance" not in v.lower()) or (lab in v) for f, v in files.items() if f.endswith(".md")),
         "9 every file that shows a chance names its calibration")
    notes = os.path.join(a.out, "INSTRUCTOR-NOTES.md")
    if os.path.exists(notes):
        md = [numbers(x) for f, v in files.items() if f.endswith(".md") for x in v.splitlines()]
        typed = [x.strip()[:70] for x in open(notes, encoding="utf-8").read().splitlines()
                 if numbers(x) and not any(numbers(x) <= m for m in md)]
        line(not typed, "10 every number in INSTRUCTOR-NOTES.md is copied from one line of the tool's files" +
             (f" (not found together: {' / '.join(typed[:3])})" if typed else ""))
    else:
        line(True, "10 no INSTRUCTOR-NOTES.md (nothing typed)")
    cf = files["INSTRUCTOR-CALIBRATION.md"]
    line((A["cal"].get("beats_all", False) or "Patterns - trust NOT claimed" in cf) and
         (A["cal"].get("fam_beats_all", False) or "Families - trust NOT claimed" in cf) or not A["cal"]["targets"],
         "11 trust is claimed only where every baseline is beaten")
    print("CHECK " + ("PASS" if ok else "FAIL"))
    sys.exit(0 if ok else 1)


def cmd_show(a):
    D = load(a.vault)
    for code in a.codes:
        c = D["canon"](code)
        g = D["reg"].get(c, {})
        print(f"{c} · {g.get('name', '')} · {g.get('status', '')} · family {g.get('family', '')}")
        print(f"  asks you to: {g.get('asks_you_to', '')}")
        for x in sorted((x for x in D["rows"] if x["code"] == c), key=lambda x: (x["year"], x["paper"], x["id"])):
            print(f"  {x['year']} {x['exam']:5} {x['id']:28} sec {x['section'] or '-'} marks {x['pm'] if x['pm'] is not None else '-'}"
                  f" diff {x['diff'] or '-'} {x['rel']}")


def main():
    global ARGS
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--vault", default="/home/claude/vault")
    ap.add_argument("--out", default="")
    sp = ap.add_subparsers(dest="cmd", required=True)
    s = sp.add_parser("gate")
    s.add_argument("--preview", action="store_true")
    s.set_defaults(fn=cmd_gate)
    s = sp.add_parser("analyse")
    s.add_argument("--preview", action="store_true")
    s.set_defaults(fn=cmd_analyse)
    sp.add_parser("check").set_defaults(fn=cmd_check)
    s = sp.add_parser("show")
    s.add_argument("codes", nargs="+")
    s.set_defaults(fn=cmd_show)
    ARGS = ap.parse_args()
    if not ARGS.out:
        try:
            pre = load(ARGS.vault)["subject"]
        except SystemExit:
            pre = "XX"
        ARGS.out = os.path.join("/mnt/user-data/outputs/instructor", {"PH": "PHY", "CH": "CHE", "MA": "MAT"}.get(pre, pre))
    ARGS.fn(ARGS)


ARGS = None
if __name__ == "__main__":
    main()
