"""At both ends each word has to be the font's own ink: nothing missing, nothing more, nothing out of place."""
import json
import sys
from multiprocessing import Pool

from ink import *

HERE = os.path.dirname(os.path.abspath(__file__))
WORDS = json.loads(open(sys.argv[1] if len(sys.argv) > 1 else HERE + "/../words.js").read()[len("const WORDS = "):].rstrip().rstrip(";"))
OFF, CELL = 7, 4          # font units; the alef is some 1,300 tall
SPECK = 8                 # cells


def filled(polys, xs, ys):
    """Which of these places are inside, by nonzero winding, a row at a time."""
    n = np.zeros((len(ys), len(xs)), int)
    for P in polys:
        Q = np.roll(P, -1, 0)
        for (x0, y0), (x1, y1) in zip(P, Q):
            if y0 == y1: continue
            up = y1 > y0; r = np.flatnonzero((ys >= min(y0, y1)) & (ys < max(y0, y1)))
            if len(r): n[r] += (xs[None] < (x0 + (ys[r] - y0) * (x1 - x0) / (y1 - y0))[:, None]) * (1 if up else -1)
    return n != 0


def thick(wrong):
    """Without what's a cell or two thin: the edges, where a straight piece stands for a curve."""
    wrong = wrong[1:-1, 1:-1] & wrong[:-2, 1:-1] & wrong[2:, 1:-1] & wrong[1:-1, :-2] & wrong[1:-1, 2:]
    return int(wrong.sum())


def check(entry):
    word, letters = entry; found = []
    for end, which in enumerate("sq"):
        V = setw(word, which); ink_ = [curve(c, 12)[:-1] for k, cs in V.items() if isinstance(k, int) for c in cs]
        drawn = [[np.array(p[end], float).reshape(-1, 2) for p in l["parts"]] for l in letters]
        A, B = np.concatenate(ink_), np.concatenate([p for l in drawn for p in l]); mv = A.min(0) - B.min(0); drawn = [[p + mv for p in l] for l in drawn]
        lo, hi = A.min(0) - 40, A.max(0) + 40; xs, ys = np.arange(lo[0], hi[0], CELL), np.arange(lo[1], hi[1], CELL)
        size = np.abs(np.ptp(A, 0) - np.ptp(B, 0)).max()
        a = filled(ink_, xs, ys); b = np.any([filled(l, xs, ys) for l in drawn], 0)
        miss, more = thick(a & ~b), thick(b & ~a)
        if size > OFF or miss > SPECK or more > SPECK: found.append(f"{'naskh' if which == 's' else 'nastaliq'}: size off by {size:.0f}, {miss} cells missing, {more} too many")
    return word, found


if __name__ == "__main__":
    with Pool(8) as pool: results = pool.map(check, WORDS)
    for word, found in results:
        if found: print("WRONG", word, *found, sep="  ")
    print(len(results), "words,", sum(bool(f) for _, f in results), "wrong"); sys.exit(any(f for _, f in results))
