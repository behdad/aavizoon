"""A word as ink: each run of joined letters is one outline, whatever the font's glyphs are.  draw() numbers its points,
to match by eye."""
import sys
from auto import *
RJ = set("اأإآدذرزژوؤةء \u200c")
NDOTS = {**dict.fromkeys("بجخذزضظغفن", 1), **dict.fromkeys("تقی", 2), **dict.fromkeys("پثچژش", 3)}
def runs(w):
    r, cur = [], []
    for i, c in enumerate(w):
        if c in " \u200c": 
            if cur: r.append(cur); cur = []
            continue
        if c == "ـ": continue      # a stretch of the line: it goes with the letter before it
        cur.append(i)
        if c in RJ: r.append(cur); cur = []
    return r + ([cur] if cur else [])
def ink(w, which):
    """For each run: its bodies joined (outlines, holes), and its dots."""
    V = setw(w, which); q = which == "q"; ks = sorted(k for k in V if isinstance(k, int)); out = []
    for run in runs(w):
        cs = [c for k in ks if k in run or w[k] == "ـ" and k - 1 in run for c in V[k]]; cs = [c for x in cs for c in (outl.split(x, D) if q else [x])]
        def dotty(c):
            p = curve(c, 10)[:-1]; wd, h = np.maximum(np.ptp(p, 0), 1); A = abs(outl.area(p)); return outl.isdot(c, D) if q else len(c) == 4 and .6 < wd / h < 1.6 and .4 < A / (wd * h) < .6
        dots = [c for c in cs if dotty(c)]; body = [c for c in cs if not dotty(c)]
        while body and len(dots) > sum(NDOTS.get(w[k], 0) for k in run):      # a hole, or a small letter, the size of a dot: it's in the body, or touches it
            B = np.concatenate([curve(c, 10)[:-1] for c in body]); far = lambda c: min(np.hypot(*(B - p).T).min() for p in curve(c, 10)[:-1]) if not inside(curve(c, 10)[:-1][::3], [curve(b, 10)[:-1] for b in body if len(b) and abs(outl.area(curve(b, 10)[:-1])) > abs(outl.area(curve(c, 10)[:-1]))]).mean() > .9 else -1
            i = min(range(len(dots)), key=lambda i: far(dots[i])); body.append(dots.pop(i))
        one = join([[tuple((round(x), round(y)) for x, y in g) for g in c] for c in body]) if body else []; P = [curve(c, 16)[:-1] for c in one]; P = [p for p in P if abs(outl.area(p)) > 400]
        hole = lambda i: any(j != i and abs(outl.area(o)) > abs(outl.area(P[i])) and inside(P[i][::3], [o]).mean() > .9 for j, o in enumerate(P))
        st = lambda p: np.roll(p, -int(np.argmax(p[:, 0] + .2 * p[:, 1])), 0)
        full = lambda p, s=6: even(np.vstack([st(ccw(p)), st(ccw(p))[:1]]), max(24, round(size(np.vstack([p, p[:1]])) / s)))
        out.append(dict(letters=run, text=w[run[0]:run[-1] + 1], out=sorted([full(p) for i, p in enumerate(P) if not hole(i)], key=lambda p: -abs(outl.area(p))), holes=sorted([full(p) for i, p in enumerate(P) if hole(i)], key=lambda p: -abs(outl.area(p))), dots=dots))
    return out
def draw(name, R, every=9, px=1900):
    A = np.concatenate([p for r in R for p in r["out"]]); lo, hi = A.min(0), A.max(0); s = min(px / (hi[0] - lo[0]), 1500 / (hi[1] - lo[1])); T = lambda p: ((p - lo) * [1, -1] + [0, (hi - lo)[1]]) * s + 50; g = []
    for ri, r in enumerate(R):
        polys = [("", p) for p in r["out"][:1]] + [("bcdef"[i], p) for i, p in enumerate(r["out"][1:])] + [("hijk"[i], p) for i, p in enumerate(r["holes"])]
        g.append('<path fill="#dfe6ee" stroke="#567" fill-rule="evenodd" d="' + "".join("M" + "L".join("%.1f %.1f" % tuple(q) for q in T(p)) + "Z" for _, p in polys) + '"/>')
        for t, p in polys:
            c = T(p); n = len(c)
            for i in range(0, n, every):
                d = c[(i + 3) % n] - c[i - 3]; nrm = np.array([-d[1], d[0]]) / max(1e-6, np.hypot(*d)) * (1 if t not in "hijk" or t == "" else 1); q = c[i] - nrm * -15 if t == "" or t in "bcdef" else c[i] - nrm * 13
                g.append(f'<circle cx="{c[i][0]:.1f}" cy="{c[i][1]:.1f}" r="2.6" fill="#c00"/><text x="{q[0]:.1f}" y="{q[1]+5:.1f}" text-anchor="middle" font-size="15" font-family="sans-serif" fill="#013">{t}{i}</text>')
    W, H = (hi - lo) * s + 100; open(f"{name}.svg", "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W:.0f}" height="{H:.0f}"><rect width="100%" height="100%" fill="#fff"/>{"".join(g)}</svg>'); subprocess.run(["rsvg-convert", f"{name}.svg", "-o", f"{name}.png"], check=True); return round(W), round(H), [[len(p) for p in r["out"]] + ["holes"] + [len(p) for p in r["holes"]] + [f"dots {len(r['dots'])}"] for r in R]
