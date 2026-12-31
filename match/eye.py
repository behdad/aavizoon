"""Words with their letters matched by eye, as pins.py has them."""
import sys

from ink import *
from pins import E, LIFT

# the word each was numbered in: the same shape elsewhere can start its numbers a point off
SRC = {"تا": ("بابا", 0), "با": ("بابا", 0), "حو": ("خورشید", 0), "ثر": ("پروانه", 0), "یا": ("دریا", 2), "پر": ("پروانه", 0), "بر": ("پروانه", 0), "یز": ("پروانه", 0), "نه": ("پروانه", 3), "به": ("پروانه", 3), "هر": ("خواهر", 2), "سه": ("مدرسه", 2)}; CAN = {}
def canon(t, v, C, w):
    """This run's contours with the numbers they had in the picture they were pinned on."""
    if t not in SRC or SRC[t][0] == w: return C
    if (t, v) not in CAN: CAN[t, v] = conts(ink(SRC[t][0], v)[SRC[t][1]])
    K = CAN[t, v]; mv = C[""].min(0) - K[""].min(0); d, dy = np.ptp(C[""], 0) - np.ptp(K[""], 0)
    if v == "s" and abs(dy) < 4 and 3 < abs(d) < 160:      # the same letters on a longer or shorter line: only its straight part gives
        P = K[""]; flat = np.abs(np.roll(P[:, 1], -2) - np.roll(P[:, 1], 2)) < .05; lo, hi = -1e9, 1e9
        for k in E[t]["cut"][0]:
            on = flat & (np.abs(P[:, 1] - P[k, 1]) < 8) & (np.abs(P[:, 0] - P[k, 0]) < 400); lo, hi = max(lo, P[on, 0].min()), min(hi, P[on, 0].max())
        assert hi - lo > -d + 5, (w, t, "no room on the line", lo, hi, d)
        return {k: np.c_[np.interp(p[:, 0], [lo - 1e4, lo, hi, hi + 1e4], [lo - 1e4, lo, hi + d, hi + d + 1e4]), p[:, 1]] + mv for k, p in K.items()}
    d = max(abs(d), abs(dy))
    assert set(K) == set(C) and d < 6, (w, t, v, "another shape here", d, list(C), list(K)); return {k: p + mv for k, p in K.items()}
def seg(C, a, b, last):
    """Along a contour from a to b; or straight across, if they're on two."""
    (ca, ia), (cb, ib) = a, b; P = C[ca]
    if ca != cb or last: return np.array([C[ca][ia % len(C[ca])], C[cb][ib % len(C[cb])]], float)
    n = len(P); s = 1 if ca == "" or ca in "bcdefg" else -1; k = (ib - ia) * s % n
    if k > n * .7: k -= n      # pinned a hair the wrong way round
    return np.array([P[(ia + s * np.sign(k) * j) % n] for j in range(abs(k) + 1)], float) if k else np.array([P[ia % n]] * 2, float)
def tok(t): t = t.lstrip("/"); return (t[0], int(t[1:])) if t[0].isalpha() else ("", int(t))
def conts(r): return {"": r["out"][0], **{"bcdefg"[i]: p for i, p in enumerate(r["out"][1:])}, **{"hijk"[i]: p for i, p in enumerate(r["holes"])}}
def lineup(S, Q, pins, step=11):
    """Both outlines cut up by the pins, each stretch evenly: (a, b, where each pin is)."""
    raw = [x.split("=") for x in pins.split()]; p = [tuple(map(tok, x)) for x in raw]; J = [tuple(t[0] == "/" for t in x) for x in raw]; A, B, at = [], [], []; L = lambda s: np.hypot(*np.diff(s, axis=0).T).sum()
    def ev(s, n): d = np.r_[0, np.cumsum(np.hypot(*np.diff(s, axis=0).T))]; u = np.linspace(0, d[-1], n + 1)[:-1]; return np.c_[np.interp(u, d, s[:, 0]), np.interp(u, d, s[:, 1])]
    for (a, b), (c, e), (js, jq) in zip(p, p[1:] + p[:1], J[1:] + J[:1]):
        s, q = seg(S, a, c, js), seg(Q, b, e, jq); n = max(2, round(max(L(s), L(q)) / step)); at.append(sum(map(len, A))); A.append(ev(s, n)); B.append(ev(q, n))
    return np.concatenate(A), np.concatenate(B), {x.split("=")[0]: k for x, k in zip(pins.split(), at)}
def run_by_eye(r, z, e, w):
    t = "".join(w[k] for k in r["letters"]); cs, cq = canon(t, "s", conts(r), w), canon(t, "q", conts(z), w); out = [[] for _ in r["letters"]]
    for x in e.get("pieces", [e]):
        a, b, at = lineup(cs, cq, x["pins"]); n = len(a); L = x.get("letters", range(len(r["letters"]))); K = len(L); cuts = [(at[str(u)], at[str(l)]) for u, l in x.get("cut", [])]; assert len(cuts) == K - 1, (t, "cuts"); rng = lambda i, j: np.arange(i, j + 1 if j >= i else j + 1 + n) % n; m = np.zeros((n, 2))
        if "bend" in x: ks = sorted((at[k], v) for k, v in x["bend"].items()); m = np.stack([np.interp(np.arange(n), [k for k, _ in ks], [(v if isinstance(v, tuple) else (v, 0))[a] for _, v in ks], left=0, right=0) for a in (0, 1)], 1)
        for k in range(K):
            lo_, hi_ = (cuts[k-1] if k else None), (cuts[k] if k < K - 1 else None)
            ix = np.r_[rng(lo_[0], hi_[0]), rng(hi_[1], lo_[1])] if lo_ and hi_ else rng(hi_[1], hi_[0]) if hi_ else rng(lo_[0], lo_[1]) if lo_ else np.arange(n)
            out[L[k]].append((a[ix], b[ix], m[ix]) if m[ix].any() else (a[ix], b[ix]))
    for h, k, x, y in e.get("sink", []): c = cs[h][::-1][::2]; out[k].append((c, np.repeat(((cq[""][x] + cq[""][y]) / 2)[None], len(c), 0)))
    for x, y, k, pins in e.get("hole", []): u, v, _ = lineup({"": cs[x]}, {"": cq[y]}, pins); out[k].append((u[::-1], v[::-1]))
    for x, y, k, pins in e.get("extra", []): out[k].append(lineup({"": cs[x]}, {"": cq[y]}, pins)[:2])
    return out
WIDE, TIGHT = 240, 70      # the least and the most room between two pieces of a word, in nastaliq
def kern(w, out):
    """How far to move each letter of the nastaliq word: the font kerns only some of its pairs (not the رخ of درخت), so a piece
    that's left far behind goes nearer to those before it, over or under them, and one that touches them, off."""
    line = lambda k: np.concatenate([even(np.vstack([p[1], p[1][:1]]), max(24, round(size(p[1]) / 12))) for i, _, ps in out if i == k for p in ps]); by = {}; done = None; at = 0
    for run in runs(w):
        B = np.concatenate([line(k) for k in run]) + [at, 0]
        if done is not None:
            gap = lambda x: min(np.hypot(*np.moveaxis(done[i:i + 200, None] - (B + [x, 0])[None], 2, 0)).min() for i in range(0, len(done), 200))
            x = 0; g = gap(0)
            while g > WIDE and x < 600: x += max(4, (g - WIDE) / 2); g = gap(x)
            while g < TIGHT and -400 < x <= 0: x -= 4; g = gap(x)
            at += x; B = B + [x, 0]
        done = B if done is None else np.concatenate([done, B]); by.update({k: at for k in run})
    return by
def eyed(w):
    """The word's letters as word() gives them, with the runs in E matched by eye."""
    S, Q = ink(w, "s"), ink(w, "q"); L, sh = word(w); out = []; by = {}; i = 0
    for l in L:                       # which letters each of word()'s shapes is
        ch = [k for k in range(i, len(w)) if w[k] not in " \u200c"][:len(l["ch"].replace(" ", "").replace("\u200c", ""))]; by[ch[0]] = (ch, l); i = ch[-1] + 1
    for k in [k for k in by if len(by[k][0]) == 2 and w[by[k][0][0]] in RJ and w[by[k][0][1]] not in " \u200c"]:
        (k0, k1), l = by[k]; nb = len(l["parts"]) - l["nd"]; ps, ds = l["parts"][:nb], l["parts"][nb:]; assert nb == 2 and sum(w[k] in DOTTED for k in (k0, k1)) == bool(ds), (w, nb, len(ds))
        for k, p in zip((k0, k1), sorted(ps, key=lambda p: -p[0][:, 0].mean())): d = ds if w[k] in DOTTED else []; by[k] = ([k], dict(l, ch=w[k], parts=[p, *d], nd=len(d)))
    for r, z in zip(S, Q):
        t = "".join(w[k] for k in r["letters"]); e = E.get(t)
        if not e or w in KEEP:
            out += [(k, l["ch"], [(p, q - [sh, 0]) for p, q in l["parts"]]) for k, (_, l) in sorted(by.items()) if k in r["letters"]]; continue
        for x in "s", "q": 
            c = conts(r if x == "s" else z); v = NUM.get((t, x)); v = v or v; assert v is None or v == {k: len(p) for k, p in c.items()}, (w, t, x, {k: len(p) for k, p in c.items()})
        B = run_by_eye(r, z, e, w); dots = [d for k in r["letters"] if k in by for d in by[k][1]["parts"][len(by[k][1]["parts"]) - by[k][1]["nd"]:]]
        for p, q in dots:             # each dot to its own letter: the one whose plain body is over or under it
            c = e["dots"][len([1 for d in dots if d[0][:, 0].mean() > p[:, 0].mean()])] if "dots" in e else min(range(len(B)), key=lambda k: (w[r["letters"][k]] not in DOTTED, abs((B[k][0][0][:, 0].min() + B[k][0][0][:, 0].max()) / 2 - p[:, 0].mean()))); B[c].append((p, q + [-sh, LIFT.get(f"{w}:{t}", LIFT.get(t, {})).get(c, 0)]))
        if "dot" in e: k, *by_ = e["dot"]; p, q = B[k][-1]; B[k][-1] = (p, q + by_)
        for k, v in e.get("push", {}).items(): B[k] = [(x[0], x[1], (x[2] if len(x) > 2 else 0) + np.tile(np.array(v, float), (len(x[0]), 1))) for x in B[k]]
        for k, v in e.get("dotpush", {}).items(): n = NDOTS[w[r["letters"][k]]]; B[k][-n:] = [(x[0], x[1], np.tile(np.array(v, float), (len(x[0]), 1))) for x in B[k][-n:]]
        out += [(k, w[k], b) for k, b in zip(r["letters"], B)]
    by = kern(w, out); out = [(k, c, [(p[0], p[1] + [by[k], 0], *p[2:]) for p in ps]) for k, c, ps in out]
    out = [dict(ch=c, col=COL[n % 8], parts=p) for n, (_, c, p) in enumerate(out)]
    A = np.concatenate([p[0] for l in out for p in l["parts"]]); B = np.concatenate([p[1] for l in out for p in l["parts"]]); s = (A[:, 0].max() + A[:, 0].min() - B[:, 0].max() - B[:, 0].min()) / 2
    for l in out: l["parts"] = [(p[0], p[1] + [s, 0], *p[2:]) for p in l["parts"]]
    return out
KEEP = {"نستعلیق"}      # "nastaliq is now perfect!": left as it is
DOTTED = set("بپتثجچخذزژشضظغفقنی"); NUM = {("گل", "s"): {"": 1644, "b": 252}, ("گل", "q"): {"": 1870, "b": 196, "h": 107}, ("ها", "s"): {"": 963, "h": 232, "i": 160}, ("ها", "q"): {"": 717}}
at_t = lambda p, t: (1 - t) * p[0] + t * p[1] + (4 * t * (1 - t) * p[2] if len(p) > 2 else 0)
def sheet(name, rows, T=(0, .2, .4, .6, .8, 1), px=2100):
    pth = lambda P: "M" + "L".join(f"{x:.0f} {y:.0f}" for x, y in P) + "Z"; bx = []; o = []; Y = 0
    for L in rows: A = np.concatenate([q for l in L for p in l["parts"] for q in p[:2]]); bx.append((A.min(0) - 70, A.max(0) + 70))
    cw = max(h[0] - l[0] for l, h in bx)
    for L, (lo, hi) in zip(rows, bx):
        for i, t in enumerate(T): o.append(f'<g transform="translate({i*cw + (cw-(hi[0]-lo[0]))/2 - lo[0]:.0f},{Y + hi[1]:.0f}) scale(1,-1)">' + "".join(f'<path d="{"".join(pth(at_t(p, t)) for p in l["parts"])}" fill="{l["col"]}" stroke="{l["col"]}" stroke-width="3"/>' for l in L) + "</g>")
        Y += hi[1] - lo[1]
    open(name + ".svg", "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {len(T)*cw:.0f} {Y:.0f}" width="{px}"><rect width="100%" height="100%" fill="#fff"/>{"".join(o)}</svg>'); subprocess.run(["rsvg-convert", name + ".svg", "-o", name + ".png"], check=True)
if __name__ == "__main__":
    sheet(sys.argv[1], [eyed(w) for w in sys.argv[2:]], T=(0, .2, .4, .6, .8, 1), px=2000)
