# Contributing

Thank you for helping. Corrections, new chapters and translations are all welcome, in English or Bahasa
Indonesia. Bahasa Indonesia: [CONTRIBUTING.id.md](CONTRIBUTING.id.md).

For a small fix (a typo, a broken link), edit the file on GitHub and open a pull request. For anything
larger, open an issue first so the work is not done twice.

## Set up

```bash
git clone https://github.com/osgeoid/scientific-figures.git
cd scientific-figures
conda env create -f environment.yml
conda activate scientific-figures
python tools/site.py preview
```

You also need [Quarto](https://quarto.org/docs/get-started/) 1.11 or later on your PATH. `preview` opens
the site in your browser and reloads it as you save.

## Write or change a chapter

- The chapters are executed notebooks in `en/` and `id/`. Edit the notebook itself. A new chapter is a notebook
  `en/NN-name.ipynb`; add its slug, title and summary to `tutorial.yml`.
- Follow the shape of the existing chapters (Chapter 4 is the first full one): front matter with `glance`,
  learning objectives, "Before running", numbered sections, "Look before moving on" after a figure, the reasons for
  the figure, a checkpoint at the end, troubleshooting, what comes next.
- **Use plain titles.** The titles of the tutorial, chapters, sections and figures name the subject or the method:
  "Correlation maps and many tests", not a metaphor or wordplay. File names follow the title.
- **Measure it or cite it.** Every number and fact comes from a cell output in the same chapter or from a row of
  `ledger.md`, cited in the text as "ledger L1". A cited row is a source you have read, with the page; a row still
  marked VERIFY may not be relied on. Add the row first, then the sentence.
- Before you commit a notebook, restart the kernel and run all cells, so the saved outputs are complete and in
  order, and the checkpoint at the end passes.

## Every figure carries its reasons

This is the rule the tutorial is built on (Chapters 1 to 3).

1. Draw the figure with `figures/figkit` at its final size (`fk.new_figure`), in the house style
   (`figures/paper.mplstyle`), and save it with `fk.save_figure(fig, "<figure-id>")`. That writes
   `figures/out/<figure-id>.pdf`, `.png` and an audit file; `figures/out/` is not committed.
2. Write `figures/rationale/<figure-id>.yml`: the message, the caption, every design decision with the principles
   behind it (`figures/principles.yml`), the alternatives rejected, the colour maps, and the ledger rows behind the
   data. Copy a reasons file of a similar figure as a start.
3. Run `python figures/check_figure.py <figure-id>`. It measures the saved file against the journal and the reasons
   file, and every test must pass. Show the reasons under the figure with `fk.show_reasons("<figure-id>")`.
4. Give the figure alternative text: a `#| fig-alt: "..."` line at the top of the cell that draws it, saying what a
   reader would see.
5. If the figure uses colour to mean something, add it to `figures/sets/meanings.yml` with the wording already used
   for that meaning, and check that a colour still keeps one meaning across the tutorial (Chapter 22).

A new principle needs a source first: add its ledger row, read the source, then add the principle to
`figures/principles.yml`.

## Data

Keep data small: the files in `data/` are clipped to what the chapters need, about 13 MB in all, each next to the
`make_*.py` script that made it. Record each dataset's source and terms in `ledger.md`, and keep any notice its
licence asks for in `data/`. Never copy the global attributes of a local netCDF file into a new one: they can hold
personal details.

## Correct or extend the translation

The Indonesian chapters are in `id/`, with the same file names as the English ones in `en/`. Keep the conventions of
the existing chapters: numbers in the text and in alt text with a decimal comma and a thousands dot (0,84; 4.570
profil), while code, code comments and cell outputs stay as Python prints them; years, versions and names as they are
(1981-2025, Niño 3.4); "file", not "berkas"; LU, LS, BT and BB after a coordinate (7,8 LS); figure labels and the
reasons shown under each figure in English, so both editions share one set of figures; `ledger Lnn` as it is.

1. `python tools/translations.py` lists every chapter and the state of its translation: current, stale, unstamped or
   missing.
2. To correct a sentence, edit the chapter in `id/` directly. If you change code (a comment, the alternative text of a
   figure), run the notebook again before you commit it.
3. To bring a stale translation up to date, compare the English with its previous version (`git log -p` on the file
   lists its changes; start from those made after the last stamp), update the translation, then record which version
   you translated: `python tools/translations.py stamp id/NN-name`.

A new chapter is started with `python tools/translations.py start id/NN-name`, which copies the English, translated in
place and stamped as above. Add its Indonesian title and summary to `tutorial.yml`.

## Before opening a pull request

```bash
python figures/check_figure.py --all
python tools/site.py render
```

The first checks every figure that has a reasons file (run the chapters first, so that `figures/out/` holds the
figures). The second prepares the generated pages, checks notebook sizes, renders the site and checks it. It should
end with `check_site: ok`. The site checks run on GitHub for every pull request.

## Files you should not edit

`tools/prepare.py` writes these before every render, and they are not committed: `_nav.yml`,
`_translation-status.json`, `en/_chapters.md`, `id/_chapters.md`, `en/untranslated/`,
`id/untranslated/`, `en/sources.qmd`, `id/sources.qmd`, `en/principles.qmd`, `id/principles.qmd`. Edit
`tutorial.yml`, `ledger.md` and `figures/principles.yml` instead.
