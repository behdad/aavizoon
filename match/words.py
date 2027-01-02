"""Make ../words.js: every word on the page, as each letter's points in naskh and in nastaliq."""
import hashlib, json, re, sys
from eye import *
from multiprocessing import Pool
WORDS = "ساده آویزون نسخ سلام کار نمک زمین شمع عکس نستعلیق آب بابا آبی دریا خورشید صبح شب ماه ستاره گل درخت گربه ماهی پروانه مادر پدر خواهر برادر دوست مدرسه کتاب مشق توپ چشم قصه هفته لبخند بچه‌ها نیست زرد ذرت باغ حوض خط ظرف تاج ثریا اژدها".split() + ["مهربان", "بهداد"]
WORDS += "پنیر جنگل حمام این که همیشه لیمو چهار عنکبوت نظر فنجان نارنگی محمد لیلی کشتی سحر شد شکر قرمز آچار حلزون فلفل ملخ نقاشی سرد پلیس چراغ علم لانه عمه".split()
def one(w):
    try:
        L = eyed(w); f = lambda p: [round(float(v)) for v in p.ravel()]
        loose = ["".join(w[k] for k in r["letters"]) for r in ink(w, "s") if len(r["letters"]) > 1]; loose = [t for t in loose if t not in E and w not in KEEP]
        return w, [dict(ch=l["ch"], col=l["col"], parts=[[f(x) for x in p] for p in l["parts"]]) for l in L], loose
    except Exception as e: return w, None, repr(e)[:160]
def hard(x):
    """Easy words first: fewer joins, and then the less its ink has to move.  But آب is the first, as in a first book."""
    w, L = x; a, b = (np.concatenate([np.reshape(p[k], (-1, 2)) for l in L for p in l["parts"]]) for k in (0, 1)); d = b - a
    return w != "آب", sum(len(r) - 1 for r in runs(w)), np.sqrt(((d - d.mean(0)) ** 2).sum(1).mean())
if __name__ == "__main__":
    with Pool(8) as p: R = p.map(one, WORDS)
    for w, d, note in R:
        if not d: sys.exit(f"{w}  FAILED  {note}")
        if note: print(w, "matched by program, not by eye:", *note)
    old = dict(json.load(open(HERE + "/nastaliq.json")))      # as it was approved
    R = sorted([[w, old[w] if w in KEEP else d] for w, d, _ in R], key=hard); assert R[-1][0] == "نستعلیق"
    text = "const WORDS = " + json.dumps(R, ensure_ascii=False, separators=(",", ":")) + ";\n"
    open(HERE + "/../words.js", "w").write(text); print(len(R), "words")
    page = open(HERE + "/../index.html").read(); v = hashlib.sha256(text.encode()).hexdigest()[:8]      # not to get old words from a cache
    open(HERE + "/../index.html", "w").write(re.sub(r'words\.js(\?v=\w+)?"', f'words.js?v={v}"', page))
