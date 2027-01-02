# Aavizoon

**https://behdad.org/aavizoon/**

Persian words in plain, flat letters turn into Nastaliq. Each letter keeps its colour on the way, for learners to see
why Nastaliq reads as it does: which part of the hanging word is the letter they know.

The name: آویزون, *aavizoon*, is "hanging" in everyday Persian, and *Nastaliq* is *Naskh* and *Taʿliq*, "hanging".

Slide, or press Play (or the space bar, or tap the word). Swipe, or press the arrow keys, for another word.

Or press Read: a word in Nastaliq, all in one colour. Read it, then tap to see it go back to plain.

## How it's made

Not from the fonts' own glyphs. A Nastaliq font cuts a word where it suits the font, which isn't where a reader sees one
letter end and the next begin. So:

1. A run of joined letters is made one outline, in both fonts (`match/ink.py`).
2. The points of both outlines are numbered in a picture (`match/number.py`), and matched **by eye**: this place on the
   plain word is that place on the Nastaliq one (`match/pins.py`, which says how they're written).
3. So is where each letter begins: where the line runs flat, so that all of the rise belongs to the letter that rises. A
   tooth has the shoulder to its right.
4. Between two pins the outline is spaced evenly, and each point goes straight from its one place to the other,
   or a little way round, where letters would cross (`match/eye.py`).
5. The font kerns only some pairs of letters, so the pieces of a word are moved nearer, or apart, where they need it, as with
   the رخ of درخت.  A dot that the font hides under another letter, as in نمک, is
   moved clear, and dots that it has far under the word, as in چشم, are nearer.

Only the dots, and most letters that stand alone, are matched by program (`match/auto.py`).

The page is `index.html` with `words.js`, and needs nothing else, but for the web fonts of its own text.

Once visited, it works offline too, and can be installed from the browser's menu (`sw.js`, `manifest.webmanifest`). Each file's
address in `index.html` ends with the start of its SHA-256, to be changed with the file; `words.py` does it for `words.js`.

## To build the words again

Python with numpy, fontTools and skia-pathops, and HarfBuzz's `hb-shape`. Put the two fonts in `match/fonts/`:
[`Vazirmatn[wght].ttf`](https://github.com/google/fonts/tree/main/ofl/vazirmatn) and
[`IranNastaliq.ttf`](https://github.com/farsi-fonts/fonts-irannastaliq). Then:

    cd match
    python words.py     # makes ../words.js
    python test.py      # at both ends each word has to be the font's own ink

To add a word, put it in `words.py`. (The words are put in order, easy to hard: by how many joins a
word has, and then how far its ink moves.) Where its letters join in a way that isn't in `pins.py` yet, they're matched by
program, which often gets them wrong, and `words.py` says which: number them with `python number.py WORD` (this needs
`rsvg-convert`), and pin them.

## Credits

By [Behdad Esfahbod](https://behdad.org/), made with Claude.

The letters are from [Vazirmatn](https://github.com/rastikerdar/vazirmatn), by Saber Rastikerdar, and
[IranNastaliq](https://github.com/farsi-fonts/fonts-irannastaliq), both under the SIL Open Font License (`OFL.txt`).

Vazirmatn isn't a Naskh, but a modern, simplified face: what's on screens in Iran, with a line that's straight, so that it's
seen to hang. (The code in `match/` says "naskh" for it.)

The code is under the MIT license (`LICENSE`).
