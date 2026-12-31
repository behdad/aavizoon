"""Number the outlines of a word's joined letters, plain and nastaliq, to pin them by eye:  python number.py WORD ..."""
import sys

from ink import *

for n, word in enumerate(sys.argv[1:]):
    for which in "sq":
        for i, run in enumerate(ink(word, which)):
            if run["out"]:
                print(word, "".join(word[k] for k in run["letters"]), draw(f"{n}-{i}-{'naskh' if which == 's' else 'nastaliq'}", [run], max(len(run["out"][0]) // 75, 6)))
