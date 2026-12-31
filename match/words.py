"""Make ../words.js: every word on the page, as each letter's points in naskh and in nastaliq."""
import hashlib, json, re, sys
from eye import *
from multiprocessing import Pool
WORDS = "نسخ سلام کار نمک زمین شمع عکس نستعلیق آب بابا آبی دریا خورشید صبح شب ماه ستاره گل درخت گربه ماهی پروانه مادر پدر خواهر برادر دوست مدرسه کتاب مشق توپ چشم قصه هفته لبخند بچه‌ها نیست زرد ذرت باغ حوض خط ظرف تاج ثریا اژدها".split() + ["مهربان"]
# With ـ after the letter.  Only where calligraphers stretch one: س and ش best, or before a last ه; never a first ب, or before ا or ع.
STRETCHED = "قصـه عکـس عسـل کاسـه مدرسـه".split()
def one(w):
    try:
        L = eyed(w); f = lambda p: [round(float(v)) for v in p.ravel()]
        loose = [r["text"] for r in ink(w, "s") if len(r["letters"]) > 1]; loose = [t for t in loose if t not in E and w not in KEEP]
        return w, [dict(ch=l["ch"], col=l["col"], parts=[[f(x) for x in p] for p in l["parts"]]) for l in L], loose
    except Exception as e: return w, None, repr(e)[:160]
if __name__ == "__main__":
    with Pool(8) as p: R = p.map(one, WORDS + STRETCHED)
    for w, d, note in R:
        if not d: sys.exit(f"{w}  FAILED  {note}")
        if note: print(w, "matched by program, not by eye:", *note)
    old = dict(json.load(open(HERE + "/nastaliq.json")))      # as it was approved
    R = sorted([[w, old[w] if w in KEEP else d] for w, d, _ in R], key=lambda x: len(x[1]))      # short to long
    js = lambda name, keep: f"const {name} = " + json.dumps([x for x in R if keep("ـ" in x[0])], ensure_ascii=False, separators=(",", ":")) + ";\n"
    text = js("WORDS", lambda s: not s) + js("STRETCHED", lambda s: s)
    open(HERE + "/../words.js", "w").write(text); print(len(R), "words")
    page = open(HERE + "/../index.html").read(); v = hashlib.sha256(text.encode()).hexdigest()[:8]      # not to get old words from a cache
    open(HERE + "/../index.html", "w").write(re.sub(r'words\.js(\?v=\w+)?"', f'words.js?v={v}"', page))
