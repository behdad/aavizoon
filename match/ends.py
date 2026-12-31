"""A word set in each of the two fonts: Vazirmatn, scaled so that its alef is as tall, and IranNastaliq."""
import json, subprocess, numpy as np, os
from fontTools.ttLib import TTFont
import outl
HERE = os.path.dirname(os.path.abspath(__file__))
NQ = os.environ.get("NASTALIQ", HERE + "/fonts/IranNastaliq.ttf")
NS = os.environ.get("NASKH", HERE + "/fonts/Vazirmatn[wght].ttf")
WG = 400
COL = ["#c84e4e", "#2f6db3", "#3d8b4f", "#c77d1e", "#7a4fb0", "#1f8f94", "#a8457e", "#6b6b2a"]
fq, fs = TTFont(NQ), TTFont(NS); gq, gz = fq.getGlyphSet(), fs.getGlyphSet(location={"wght": WG})
def height(gs, n):
    P = np.concatenate([outl.sample(c, 5)[0] for c in outl.contours(gs, n)]); return np.ptp(P[:, 1])
SQ, SS = 1.0, height(gq, fq.getBestCmap()[0x627]) / height(gz, fs.getBestCmap()[0x627])
def setw(word, which):
    """{letter's place in the word: [contours, as curves]}, with the word's end (left) at 0, on the baseline."""
    f, gs, k, v = (NQ, gq, SQ, []) if which == "q" else (NS, gz, SS, ["--variations=wght=%d" % WG])
    out, x = {}, 0
    for g in json.loads(subprocess.run(["hb-shape", "--output-format=json", *v, f, word], capture_output=True, text=True, check=True).stdout):
        for c in outl.contours(gs, g["g"]):
            out.setdefault(g["cl"], []).append([tuple(((p[0] + x + g["dx"]) * k, (p[1] + g["dy"]) * k) for p in s) for s in c])
        x += g["ax"]; out.setdefault("names", {}).setdefault(g["cl"], []).append(g["g"])
    out["w"] = x * k; return out
def d(c): return f"M{c[0][0][0]:.1f} {c[0][0][1]:.1f}" + "".join(("L%.1f %.1f" % s[1]) if len(s) == 2 else "Q%.1f %.1f %.1f %.1f" % (*s[1], *s[2]) for s in c) + "Z"
