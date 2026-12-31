"""Outlines: a glyph's contours as curves, points along them, and the dots."""
import math

import numpy as np
from fontTools.pens.basePen import decomposeQuadraticSegment
from fontTools.pens.recordingPen import DecomposingRecordingPen

STEP = 14


def contours(gs, name):
    """Each contour as curves: a list of segments (p0, p1) or (p0, c, p1)."""
    pen = DecomposingRecordingPen(gs); gs[name].draw(pen); out, cur, at, start = [], [], None, None
    for op, a in pen.value:
        if op == "moveTo": cur, at, start = [], a[0], a[0]
        elif op == "lineTo":
            if a[0] != at: cur.append((at, a[0]))
            at = a[0]
        elif op == "qCurveTo":
            if a[-1] is None:
                o = a[:-1]; at = start = ((o[-1][0] + o[0][0]) / 2, (o[-1][1] + o[0][1]) / 2); a = o + (at,)
            for c, p in decomposeQuadraticSegment(a) if len(a) > 1 else []:
                if c == at or c == p: cur.append((at, p)) if p != at else None
                else: cur.append((at, c, p))
                at = p
            if len(a) == 1 and a[0] != at: cur.append((at, a[0])); at = a[0]
        elif op in ("closePath", "endPath"):
            if at != start: cur.append((at, start))
            if len(cur) > 1: out.append(cur)
    return out


def sample(segs, step=STEP):
    """Points and the direction there; at a corner, several at one point, turning."""
    P, T = [], []; ends = []
    for s in segs:
        s = [np.array(p, float) for p in s]; ends.append((s[1] - s[0], s[-1] - s[-2]))
    ang = lambda v: math.atan2(v[1], v[0])
    for i, s in enumerate(segs):
        s = [np.array(p, float) for p in s]; a, b = ang(ends[i - 1][1]), ang(ends[i][0]); turn = (b - a + math.pi) % (2 * math.pi) - math.pi
        k = 1 if abs(turn) < .15 else max(3, 1 + math.ceil(abs(turn) / .25))
        for j in range(k): P.append(s[0]); T.append(a + turn * (j / (k - 1) if k > 1 else .5))
        L = sum(np.hypot(*(s[j + 1] - s[j])) for j in range(len(s) - 1)); n = max(1, round(L / step))
        for j in range(1, n):
            t = j / n
            if len(s) == 2: P.append(s[0] + t * (s[1] - s[0])); T.append(b)
            else:
                P.append((1-t)**2 * s[0] + 2*t*(1-t) * s[1] + t*t * s[2]); d = (1-t) * (s[1] - s[0]) + t * (s[2] - s[1]); T.append(ang(d))
    return np.array(P), np.unwrap(np.array(T))


def area(P):
    x, y = P[:, 0], P[:, 1]
    return .5 * float(np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y))


def split(segs, D):
    """A contour of touching dots, as one contour for each."""
    P, _ = sample(segs, 5); A = abs(area(P)); w, h = np.ptp(P, 0)
    k = round(A / D[0])
    if k < 2 or k > 3 or max(w, h) > 2.7 * D[1] or min(w, h) > 2.5 * D[1]: return [segs]
    V = np.array([s[0] for s in segs]); n = len(V); best = None
    for i in range(n):
        for j in range(i + 2, n):
            if (i - j) % n < 2: continue
            a = abs(area(V[i:j + 1])); r = min(a, A - a)
            if r < .6 * D[0]: continue
            d = np.hypot(*(V[i] - V[j]))
            if best is None or d < best[0]: best = (d, i, j)
    if not best or best[0] > .5 * D[1]: return [segs]
    _, i, j = best; a = segs[i:j]; b = segs[j:] + segs[:i]
    cl = lambda s: s + ([(s[-1][-1], s[0][0])] if tuple(s[-1][-1]) != tuple(s[0][0]) else [])
    parts = split(cl(a), D) + split(cl(b), D)
    return parts if all(isdot(p, D) for p in parts) else [segs]


def isdot(segs, D):
    P, _ = sample(segs, 5); w, h = np.ptp(P, 0); A = abs(area(P))
    return .7 * D[0] < A < 1.35 * D[0] and max(w, h) < 1.45 * D[1] and min(w, h) > .6 * D[1] and A > .4 * w * h


def curve(segs, k=24):
    P = []
    for s in segs:
        s = [np.array(p, float) for p in s]
        for t in np.arange(k) / k: P.append(s[0] + t * (s[1] - s[0]) if len(s) == 2 else (1-t)**2 * s[0] + 2*t*(1-t) * s[1] + t*t * s[2])
    return np.array(P + [np.array(segs[-1][-1], float)])


def even(P, n):
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); t = np.linspace(0, s[-1], n + 1)[:-1]; return np.stack([np.interp(t, s, P[:, 0]), np.interp(t, s, P[:, 1])], 1)


def size(P):
    return np.hypot(*np.diff(P, axis=0).T).sum()


def dot(A, B):
    """Corner to corner: top, left, bottom, right."""
    r = []
    for c in (A, B):
        P = curve(c, 12)[:-1]
        if area(P) < 0: P = P[::-1]
        m = (P.max(0) + P.min(0)) / 2; at = [int(np.argmax((P - m) @ np.array(v))) for v in ((0, 1), (-1, 0), (0, -1), (1, 0))]; q = []
        for i, j in zip(at, at[1:] + at[:1]): seg = P[np.arange(i, i + (j - i) % len(P) + 1) % len(P)]; q.append(even(seg, 8))
        r.append(np.concatenate(q))
    return r
