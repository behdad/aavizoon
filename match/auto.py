"""The first try, by program: which part of a plain letter becomes which part of the nastaliq one, by walking round both
outlines together.  It still does the letters that stand alone, and the dots; joined ones are in pins.py, by eye."""
import json, sys, numpy as np
from ends import *
from outl import curve, even, dot, size
D = (67055, 330)
def inside(P, polys):
    n = np.zeros(len(P), int)
    for C in polys:
        a, b = C, np.roll(C, -1, 0); s = (b[None, :, 0] - a[None, :, 0]) * (P[:, None, 1] - a[None, :, 1]) - (P[:, None, 0] - a[None, :, 0]) * (b[None, :, 1] - a[None, :, 1])
        up = (a[None, :, 1] <= P[:, None, 1]) & (b[None, :, 1] > P[:, None, 1]); dn = (a[None, :, 1] > P[:, None, 1]) & (b[None, :, 1] <= P[:, None, 1]); n += (up & (s > 0)).sum(1) - (dn & (s < 0)).sum(1)
    return n != 0
def near(P, polys, d):
    r = inside(P, polys)
    for C in polys: r |= np.sqrt(((P[:, None] - C[None]) ** 2).sum(2)).min(1) < d
    return r
def ccw(P): return P if outl.area(P) > 0 else P[::-1]
def parts(cs, q, dots):
    """A letter's contours: bodies, holes, dots."""
    cs = [c for x in cs for c in (outl.split(x, D) if q else [x])]; polys = [curve(c, 10)[:-1] for c in cs]; B, H, T = [], [], []
    for i, (c, p) in enumerate(zip(cs, polys)):
        w, h = np.maximum(np.ptp(p, 0), 1); A = abs(outl.area(p))
        if A < 200: continue
        if any(j != i and abs(outl.area(o)) > A and np.sign(outl.area(o)) != np.sign(outl.area(p)) and inside(p[::3], [o]).mean() > .9 for j, o in enumerate(polys)): H.append(ccw(p))
        elif c in dots: T.append(c)
        else: B.append((c, ccw(p)))
    if not q:   # a lengthening piece is part of the letter it's on
        ext = [x for x in B if len(x[0]) == 4 and len(B) > 1 and abs(abs(outl.area(x[1])) - np.prod(np.ptp(x[1], 0))) < 1]
        for e in ext:
            m = max((x for x in B if x is not e), key=lambda x: abs(outl.area(x[1])) if near(e[1], [x[1]], 5).any() else 0); lx, x0 = e[1][:, 0].min(), m[1][:, 0].min()
            if lx < x0 and abs(e[1][:, 1].min() - m[1][np.abs(m[1][:, 0] - x0) < 1, 1].min()) < 3: m[1][np.abs(m[1][:, 0] - x0) < 1, 0] = lx; B = [x for x in B if x is not e]
    return [b[1] for b in B], H, T
def feats(P, right, left):
    n = len(P); d = np.roll(P, -2, 0) - np.roll(P, 2, 0); th = np.arctan2(d[:, 1], d[:, 0]); lo, hi = P.min(0), P.max(0); u = (P - lo) / np.maximum(hi - lo, 200)
    return th, u, np.where(near(P, right, 12), 1, 0) + np.where(near(P, left, 12), 2, 0) if (right or left) else np.zeros(n, int)
def corners(P, R):
    """R, points along P, with the nearest one put on each corner of P, not to clip it."""
    P = P[np.hypot(*(P - np.roll(P, 1, 0)).T) > .5]; a = P - np.roll(P, 1, 0); b = np.roll(P, -1, 0) - P; R = R.copy()
    for k in np.flatnonzero(np.abs(np.arctan2(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0], (a * b).sum(1))) > .45): R[np.hypot(*(R - P[k]).T).argmin()] = P[k]
    return R
def walk(P, Q, la, lb, N=170):
    """The cheapest way round both at once: pairs of places."""
    P0, Q0 = P, Q; P, Q = even(np.vstack([P, P[:1]]), N), even(np.vstack([Q, Q[:1]]), N); tp, up, jp = feats(P, *la); tq, uq, jq = feats(Q, *lb)
    C = 1.0 * (1 - np.cos(tp[:, None] - tq[None])) + 3.0 * ((up[:, None] - uq[None]) ** 2).sum(2) + 1.2 * ((jp[:, None] & 1) != (jq[None] & 1)) + 1.2 * ((jp[:, None] & 2) != (jq[None] & 2))
    def starts():
        for bit in (1, 2):
            a, b = np.flatnonzero(jp & bit), np.flatnonzero(jq & bit)
            if len(a) and len(b):
                mid = lambda k, U: k[np.argmin(np.abs(U[k, 0] - U[k, 0].__getattribute__("max" if bit == 1 else "min")()) + np.abs(U[k, 1] - np.median(U[k, 1])))]
                i = mid(a, up); return i, [(mid(b, uq) + s) % N for s in range(-12, 13, 3)]
        i = int(np.argmax(up[:, 0] + up[:, 1])); return i, [(int(np.argmax(uq[:, 0] + uq[:, 1])) + s) % N for s in range(-40, 41, 4)]
    i0, js = starts(); best = None
    for j0 in js:
        c = np.roll(np.roll(C, -i0, 0), -j0, 1); c = np.pad(c, ((0, 1), (0, 1)), mode="wrap"); n = N + 1; E = np.full((n, n), np.inf); E[0, 0] = c[0, 0]; pen = .25
        for k in range(1, 2 * n - 1):
            i = np.arange(max(0, k - n + 1), min(n, k + 1)); j = k - i; v = np.full(len(i), np.inf)
            m = i > 0; v[m] = np.minimum(v[m], E[i[m] - 1, j[m]] + .6 * c[i[m], j[m]] + pen); m = j > 0; v[m] = np.minimum(v[m], E[i[m], j[m] - 1] + .6 * c[i[m], j[m]] + pen)
            m = (i > 0) & (j > 0); v[m] = np.minimum(v[m], E[i[m] - 1, j[m] - 1] + c[i[m], j[m]]); E[i, j] = v
        if best is None or E[-1, -1] < best[0]: best = (E[-1, -1], j0, E, c)
    cost, j0, E, c = best; i = j = N; path = [(N, N)]
    while i or j:
        o = [(E[i-1, j-1] + c[i, j], i-1, j-1)] if i and j else []
        if i: o.append((E[i-1, j] + .6 * c[i, j] + .25, i-1, j))
        if j: o.append((E[i, j-1] + .6 * c[i, j] + .25, i, j-1))
        _, i, j = min(o); path.append((i, j))
    path = np.array(path[::-1], float); s = path.copy()
    for _ in range(3): s[1:-1] = (s[:-2] + 2 * s[1:-1] + s[2:]) / 4       # (no jumps: a run on one side is shared out)
    s = np.stack([np.interp(np.arange(0, len(s) - 1, .5), np.arange(len(s)), s[:, k]) for k in (0, 1)], 1)
    g = lambda R, k0, x: np.stack([np.interp((x + k0) % N, np.arange(N + 1), np.append(R[:, a], R[0, a])) for a in (0, 1)], 1)
    return corners(P0, g(P, i0, s[:, 0])), corners(Q0, g(Q, j0, s[:, 1])), cost / N
def pairup(A, B, touch=()):
    """Bodies to bodies, by where they are in the letter and how big."""
    from itertools import permutations
    def f(X): al = np.concatenate(X); lo, h = al.min(0), np.maximum(np.ptp(al, 0), 300); t = sum(abs(outl.area(p)) for p in X); return [np.array([*((p.mean(0) - lo) / h), .6 * (abs(outl.area(p)) / t) ** .5]) for p in X]
    if len(A) > 5 or len(B) > 5: raise ValueError("too many bodies")
    if touch and len(A) == 1 and len(B) > 1:      # the plain letter's one body is the one that's joined on
        t = [near(p[::2], list(touch), 12).any() for p in B]
        if sum(t) == 1: i = t.index(True); return [(0, i)], [], [j for j in range(len(B)) if j != i]
    a, b = f(A), f(B); big, small, sw = (a, b, 0) if len(a) >= len(b) else (b, a, 1)
    best = min(permutations(range(len(big)), len(small)), key=lambda p: sum(((big[x] - small[y]) ** 2).sum() for y, x in enumerate(p)) - .5 * sum(big[x][2] for x in p)); rest = [i for i in range(len(big)) if i not in best]
    return ([(y, x) for y, x in enumerate(best)], [], rest) if sw else ([(x, y) for y, x in enumerate(best)], rest, [])
def join(cs):
    """Outlines that touch, as one."""
    import pathops
    from fontTools.pens.recordingPen import RecordingPen
    p = pathops.Path(); pen = p.getPen()
    for c in cs:
        pen.moveTo(c[0][0])
        for g in c: pen.lineTo(g[1]) if len(g) == 2 else pen.qCurveTo(*g[1:])
        pen.closePath()
    p.simplify(fix_winding=True, keep_starting_points=False); rp = RecordingPen(); p.draw(rp); rp2 = {"x": rp}
    class G(dict): pass
    class One:
        def draw(self, pen): rp.replay(pen)
    return outl.contours({"x": One()}, "x")
def shoulder(A, B, reach=1000, d=7):
    """The rise at the left end of A's nastaliq shape, before B: B's tooth, though the font draws it with A. (it, the rest of A), or None."""
    P = even(np.vstack([A, A[:1]]), max(120, round(size(np.vstack([A, A[:1]])) / 9))); n = len(P); at = np.flatnonzero(near(P, [B], 10))
    if not len(at): return None
    s = at[P[at, 0].argmin()]; top = bot = None; hi = lo = P[s, 1]; ih = il = s; up = True; run = 0.
    for k in range(1, n):
        i = (s - k) % n; run += np.hypot(*(P[i] - P[(i + 1) % n])); y = P[i, 1]
        if run > reach: return None
        if up:
            if y > hi: hi, ih = y, i
            elif y < hi - d: up, lo, il = False, y, i
        else:
            if y < lo: lo, il = y, i
            elif y > lo + d: top = il; break
    if top is None or P[top, 0] <= P[s, 0] + 40: return None
    c = [(s + k) % n for k in range(0, n)]; c = [i for i in c[: next(j for j, i in enumerate(c) if i == top)]]; run = 0.; best = None
    for a, b in zip(c, c[1:]):
        run += np.hypot(*(P[b] - P[a]))
        if run > reach: break
        q = np.hypot(*(P[b] - P[top]))
        if best is None or q < best[0]: best = (q, b)
    if best is None: return None
    bot = best[1]; l = [(top + k) % n for k in range((bot - top) % n + 1)]; rest = [(bot + k) % n for k in range((top - bot) % n + 1)]
    return P[l], P[rest]
def lines(P): return [(tuple(a), tuple(b)) for a, b in zip(P, np.roll(P, -1, 0)) if tuple(a) != tuple(b)]
def word(w):
    from ink import ink      # (which needs this file)
    Q, Z = setw(w, "q"), setw(w, "s"); keys = [k for k in Z if isinstance(k, int)]; kq = sorted(k for k in Q if isinstance(k, int)); keys.sort()
    for k in [k for k in keys if k not in kq]:      # one shape in the nastaliq for two letters: the plain two as one
        to = max(x for x in kq if x < k); bump = lambda c: [tuple((x + (2 if x == mx else 0), y) for x, y in g) for g in c]
        Z[to] = Z[to] + Z.pop(k)
        mx = max(p[0] for c in Z[to] for g in c for p in g); big = [c for c in Z[to] if not (len(c) == 4 and abs(outl.area(curve(c)[:-1])) < 60000)]; Z[to] = join([[tuple((round(x), round(y)) for x, y in g) for g in c] for c in big]) + [c for c in Z[to] if c not in big]
    for k in [k for k in kq if k not in keys]: raise ValueError((w, "a shape in the nastaliq with no letter", k))
    keys = [k for k in keys if k in kq]; R = set("اأإآدذرزژوؤةء \u200c"); ds, dq = ([c for r in ink(w, v) for c in r["dots"]] for v in "sq"); pz, pq = {k: parts(Z[k], 0, ds) for k in keys}, {k: parts(Q[k], 1, dq) for k in keys}; out = []; log = []
    for a, b in zip(keys, keys[1:]):       # a tooth's own shoulder, back to it
        if b != a + 1 or w[a] in R or w[b] not in "بپتثنیئ" or b + 1 not in keys: continue      # (a last ت or ن has its own, where its bowl starts)
        for i, A in enumerate(pq[a][0]):
            j = next((j for j, B in enumerate(pq[b][0]) if near(A[::2], [B], 10).any()), None)
            if j is None: continue
            c = shoulder(A, pq[b][0][j])
            if c is None: continue
            u = [ccw(curve(x, 6)[:-1]) for x in join([lines(np.round(ccw(c[0]))), lines(np.round(pq[b][0][j]))])]; u = [x for x in u if abs(outl.area(x)) > 500]
            if len(u) != 1: log.append((w[b], "not in one piece", len(u))); continue
            pq[a][0][i], pq[b][0][j] = ccw(c[1]), u[0]; log.append((w[b], "tooth from", w[a], round(np.ptp(c[0][:, 0])))); break
        else: log.append((w[b], "after", w[a], "no shoulder"))
    word.log = log
    for n, k in enumerate(keys):
        prev = n and keys[n-1] == k - 1 and w[k-1] not in R and keys[n-1]; nxt = n + 1 < len(keys) and w[k] not in R and keys[n+1] == k + 1 and keys[n+1]; has = lambda x: x is not False and x is not None and not (x == 0 and n == 0)
        lz = ([*pz[prev][0]] if n and has(prev) else [], [*pz[nxt][0]] if has(nxt) else []); lq = ([*pq[prev][0]] if n and has(prev) else [], [*pq[nxt][0]] if has(nxt) else [])
        (Ba, Ha, Ta), (Bb, Hb, Tb) = pz[k], pq[k]; P = []; pr, xa, xb = pairup(Ba, Bb, [*lq[0], *lq[1]]); cost = 0
        for a, b in pr: x, y, c = walk(Ba[a], Bb[b], lz, lq); P.append((x, y)); cost = max(cost, c)
        ga, gb = np.concatenate([p[0] for p in P]), np.concatenate([p[1] for p in P])
        sink = lambda C, F, T: np.repeat(np.mean([T[np.hypot(*(F - p).T).argmin()] for p in C[::5]], 0)[None], len(C), 0)
        hs = sorted(Ha, key=lambda c: -abs(outl.area(c))), sorted(Hb, key=lambda c: -abs(outl.area(c)))
        for a, b in zip(*hs): x, y, _ = walk(a, b, ([], []), ([], []), 60); P.append((x[::-1], y[::-1]))
        for a in hs[0][len(hs[1]):] : P.append((a[::-1], sink(a, ga, gb)[::-1]))
        for b in hs[1][len(hs[0]):] : P.append((sink(b, gb, ga)[::-1], b[::-1]))
        for i in xa: P.append((Ba[i], sink(Ba[i], ga, gb)))
        for i in xb: P.append((sink(Bb[i], gb, ga), Bb[i]))
        cx = lambda c: np.mean([s[0][0] for s in c]); Ta, Tb = sorted(Ta, key=cx), sorted(Tb, key=cx); ok = len(Ta) == len(Tb)
        if len(Ta) == len(Tb) == 3:   # the odd one out, above or below, to itself
            od = lambda T: max(range(3), key=lambda i: abs(np.mean([s[0][1] for s in T[i]]) - np.median([np.mean([s[0][1] for s in t]) for t in T])))
            a, b = od(Ta), od(Tb); Ta, Tb = [Ta[a]] + Ta[:a] + Ta[a+1:], [Tb[b]] + Tb[:b] + Tb[b+1:]
        P += [tuple(dot(a, b)) for a, b in zip(Ta, Tb)]; out.append(dict(ch=w[k:(keys[n+1] if n + 1 < len(keys) else len(w))].strip(), col=COL[n % 8], parts=P, cost=cost, dots=ok, nd=min(len(Ta), len(Tb))))
    a = np.concatenate([p[0] for l in out for p in l["parts"]]); b = np.concatenate([p[1] for l in out for p in l["parts"]]); sh = (a[:, 0].max() + a[:, 0].min() - b[:, 0].max() - b[:, 0].min()) / 2
    for l in out: l["parts"] = [(p, q + [sh, 0]) for p, q in l["parts"]]
    return out, sh
