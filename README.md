# Hanging Naskh

**https://behdad.github.io/hanging-naskh/**

Persian words in plain, flat naskh letters turn into nastaliq. Each letter keeps its colour on the way, for learners to see
why nastaliq reads as it does: which part of the hanging word is the letter they know.

The name: *nastaliq* is *naskh* and *taʿliq*, "hanging".

Slide, or press Play (or the space bar). Tap a letter to follow it alone.

## How it's made

Not from the fonts' own glyphs. A nastaliq font cuts a word where it suits the font, which isn't where a reader sees one
letter end and the next begin. So:

1. A run of joined letters is made one outline, in both fonts (`match/ink.py`).
2. The points of both outlines are numbered in a picture (`match/number.py`), and matched **by eye**: this place on the
   plain word is that place on the nastaliq one (`match/pins.py`, which says how they're written).
3. So is where each letter begins: where the line runs flat, so that all of the rise belongs to the letter that rises. A
   tooth has the shoulder to its right.
4. In the second tab a letter is stretched, with the long stroke, *keshide* (type `ـ` after it, in either font). The stroke
   belongs to that letter as far as where it's flattest; but a stretched س can be all stroke, and its teeth go into it.
   The font stretches more than a calligrapher would, so the words follow the rules noted in
   [raqim-kashida](https://github.com/aliftype/raqim-kashida/blob/main/data/arabic-nastaliq.pat): س and ش are the ones to
   stretch, and a first ب never is, as it would read as a س.
5. Between two pins the outline is spaced evenly, and each point goes straight from its one place to the other
   (`match/eye.py`).
6. The font kerns only some pairs of letters, so the pieces of a word are moved nearer, or apart, where they need it, as with
   the رخ of درخت.  A dot that the font hides under another letter, as in نمک, is moved clear.

Only the dots, and the letters that stand alone, are matched by program (`match/auto.py`).

The page is `index.html` with `words.js`, and needs nothing else.

## To build the words again

Python with numpy, fontTools and skia-pathops, and HarfBuzz's `hb-shape`. Put the two fonts in `match/fonts/`:
[`Vazirmatn[wght].ttf`](https://github.com/google/fonts/tree/main/ofl/vazirmatn) and
[`IranNastaliq.ttf`](https://github.com/farsi-fonts/fonts-irannastaliq). Then:

    cd match
    python words.py     # makes ../words.js
    python test.py      # at both ends each word has to be the font's own ink

To add a word, put it in `words.py`. Where its letters join in a way that isn't in `pins.py` yet, they're matched by
program, which often gets them wrong, and `words.py` says which: number them with `python number.py WORD` (this needs
`rsvg-convert`), and pin them.

## Credits

By [Behdad Esfahbod](https://behdad.org/), made with Claude.

The letters are from [Vazirmatn](https://github.com/rastikerdar/vazirmatn), by Saber Rastikerdar, and
[IranNastaliq](https://github.com/farsi-fonts/fonts-irannastaliq), both under the SIL Open Font License (`OFL.txt`). The
code is under the MIT license (`LICENSE`).
