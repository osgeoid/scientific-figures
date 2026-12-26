# Scientific Figures with Python: Earth Science in Indonesia

A tutorial by [OSGeo Indonesia](https://osgeo.id/) on making figures for journal papers with Python and matplotlib,
on real data about Indonesia. It follows the rain from the monsoon, ENSO and the Indian Ocean Dipole into rivers and
onto slopes that slide, turns to the solid earth under Java, and ends with the figures of one paper read together and
sent to a journal. Every figure carries its reasons: each design decision, the principle behind it, and a source that
was read. Bahasa Indonesia: [README.id.md](README.id.md).

**Read it at [osgeo.id/scientific-figures](https://osgeo.id/scientific-figures/)**, in English or Bahasa Indonesia.

![Java between the shallow Java Sea and the Indian Ocean, from ETOPO1, in the colours of Chapter 19: land from pale yellow at the coast to dark brown on the volcanoes, sea from near white to dark blue.](assets/hero/hero.webp)

**The English edition is complete**: 24 chapters in eight parts, each an executed notebook that runs in about a
minute or less. The Indonesian edition is complete as well. Each chapter starts where the one before ends:

| Part | | Chapter | Bahasa Indonesia |
|---|---|---|---|
| I. The figure | 1 | [Journal figure requirements](en/01-journal-figure-requirements.ipynb) | [Persyaratan gambar jurnal](id/01-journal-figure-requirements.ipynb) |
|  | 2 | [The Python environment and a style file](en/02-environment-and-style-file.ipynb) | [Lingkungan Python dan file gaya](id/02-environment-and-style-file.ipynb) |
|  | 3 | [The figure check and the reasons file](en/03-figure-check-and-reasons.ipynb) | [Pemeriksaan gambar dan file alasan](id/03-figure-check-and-reasons.ipynb) |
|  | 4 | [A first figure: the seasonal cycle of rainfall](en/04-first-figure-seasonal-cycle.ipynb) | [Gambar pertama: siklus musiman curah hujan](id/04-first-figure-seasonal-cycle.ipynb) |
| II. Climate: the monsoon, ENSO and the IOD | 5 | [Meet the rainfall data](en/05-meet-the-rainfall-data.ipynb) | [Mengenal data curah hujan](id/05-meet-the-rainfall-data.ipynb) |
|  | 6 | [The monsoon in twelve maps](en/06-monsoon-in-twelve-maps.ipynb) | [Monsun dalam dua belas peta](id/06-monsoon-in-twelve-maps.ipynb) |
|  | 7 | [ENSO and the Indian Ocean Dipole](en/07-enso-and-the-iod.ipynb) | [ENSO dan Dipol Samudra Hindia](id/07-enso-and-the-iod.ipynb) |
|  | 8 | [El Niño and La Niña on the map](en/08-el-nino-and-la-nina-on-the-map.ipynb) | [El Niño dan La Niña di peta](id/08-el-nino-and-la-nina-on-the-map.ipynb) |
|  | 9 | [Correlation maps and many tests](en/09-correlation-maps-and-many-tests.ipynb) | [Peta korelasi dan banyak uji](id/09-correlation-maps-and-many-tests.ipynb) |
| III. Ocean: temperature at the surface and below | 10 | [Sea surface temperature in time and longitude](en/10-sst-in-time-and-longitude.ipynb) | [Suhu permukaan laut dalam waktu dan bujur](id/10-sst-in-time-and-longitude.ipynb) |
|  | 11 | [A temperature section from Argo floats](en/11-a-temperature-section-from-argo.ipynb) | [Penampang suhu dari pelampung Argo](id/11-a-temperature-section-from-argo.ipynb) |
| IV. Weather: the MJO, wettest days and the calendar | 12 | [The MJO goes round in circles](en/12-the-mjo-goes-round-in-circles.ipynb) | [MJO berputar dalam lingkaran](id/12-the-mjo-goes-round-in-circles.ipynb) |
|  | 13 | [Wettest days, band by band](en/13-wettest-days-band-by-band.ipynb) | [Hari terbasah, pita demi pita](id/13-wettest-days-band-by-band.ipynb) |
|  | 14 | [The calendar is a circle](en/14-the-calendar-is-a-circle.ipynb) | [Kalender adalah lingkaran](id/14-the-calendar-is-a-circle.ipynb) |
| V. Water: rain and rivers | 15 | [Rain above the river](en/15-rain-above-the-river.ipynb) | [Hujan di atas sungai](id/15-rain-above-the-river.ipynb) |
|  | 16 | [How fast Java's rivers answer](en/16-how-fast-javas-rivers-answer.ipynb) | [Seberapa cepat sungai-sungai Jawa menjawab](id/16-how-fast-javas-rivers-answer.ipynb) |
| VI. Slopes: rain and landslides | 17 | [How much rain brings a slope down](en/17-how-much-rain-brings-a-slope-down.ipynb) | [Berapa banyak hujan yang meruntuhkan lereng](id/17-how-much-rain-brings-a-slope-down.ipynb) |
|  | 18 | [Landslide days among all days](en/18-landslide-days-among-all-days.ipynb) | [Hari longsor di antara semua hari](id/18-landslide-days-among-all-days.ipynb) |
| VII. The solid earth: relief and the trench | 19 | [Java between a shallow sea and a deep trench](en/19-java-between-a-shallow-sea-and-a-deep-trench.ipynb) | [Jawa di antara laut dangkal dan palung dalam](id/19-java-between-a-shallow-sea-and-a-deep-trench.ipynb) |
|  | 20 | [The slab beneath Java](en/20-the-slab-beneath-java.ipynb) | [Lempeng di bawah Jawa](id/20-the-slab-beneath-java.ipynb) |
|  | 21 | [Is the third dimension worth it?](en/21-is-the-third-dimension-worth-it.ipynb) | [Apakah dimensi ketiga sepadan?](id/21-is-the-third-dimension-worth-it.ipynb) |
| VIII. The figure set: one paper, one journal | 22 | [One colour, one meaning](en/22-one-colour-one-meaning.ipynb) | [Satu warna, satu makna](id/22-one-colour-one-meaning.ipynb) |
|  | 23 | [One set, several journals](en/23-one-set-several-journals.ipynb) | [Satu rangkaian, beberapa jurnal](id/23-one-set-several-journals.ipynb) |
|  | 24 | [Before you submit](en/24-before-you-submit.ipynb) | [Sebelum mengirim](id/24-before-you-submit.ipynb) |

The tutorial is written in English first; the Indonesian edition is translated from it, with the labels of the
figures and the reasons shown under them left in English, so that both editions share one set of figures.

## Who it is for

Researchers and students in earth and environmental science who already make plots in Python and want figures that
a journal accepts and a reader cannot misread. You should be able to read and run a Jupyter notebook.

## What it is, and is not

- **A course in figures, not a climate or hazard assessment.** The analyses are real but brief, chosen to need a
  particular kind of figure. They forecast nothing and are not an official source.
- **Every figure carries its reasons.** A reasons file per figure in `figures/rationale/` names the principle and
  the source behind each decision; `figures/check_figure.py` refuses a figure whose reasons are incomplete or cite a
  source not yet read.
- **Checked on the saved file.** Size, type, line widths, fonts, resolution, colour maps, contrast and colour-blind
  safety are measured, and Part VIII adds checks for a set of figures and against five journals.
- **Every chapter ends with a checkpoint** that stops with an error if its results are not what the text states.
- **Every number has a source**: a cell output of the same chapter, or a row of the ledger.

## Running the chapters

1. **Create the environment**: `conda env create -f environment.yml`, then `conda activate scientific-figures`. The
   chapters were run on Windows 11 with Python 3.14.10, matplotlib 3.11.2 and cartopy 0.26.0.
2. **Download this repository** (on GitHub: **Code > Download ZIP**). The data of every chapter is in `data/`,
   about 13 MB; cartopy downloads the Natural Earth coastlines the first time a map is drawn.
3. **Open the notebooks** in `en/` or `id/` with that environment's kernel and run them in order. Part I sets up the
   style file, the check and the reasons files; Part VIII reads the figures the chapters before it saved in
   `figures/out/`.

The notebooks are stored with the outputs of the author's run; running them replaces those outputs with yours.

## Data

| Data | Where it comes from | Terms | Chapters |
|---|---|---|---|
| CHIRPS v3 rainfall | Climate Hazards Center, UC Santa Barbara | CC BY 4.0 | 4 to 6, 8, 9, 12 to 16 |
| AgERA5 rainfall | Copernicus Climate Change Service | CC BY | 5 |
| RONI, ONI; DMI; RMM | NOAA CPC; NOAA PSL (HadISST1.1); Bureau of Meteorology | see the sources page | 7 to 9, 12, 15 |
| OISST v2.1 | NOAA NCEI, via NOAA PSL | see the sources page | 10 |
| Argo profiles | International Argo Program (Ifremer ERDDAP) | freely available | 11 |
| GloFAS v4 discharge | Copernicus EMS, served by the Open-Meteo Flood API | CC BY 4.0, credit Open-Meteo.com | 15, 16 |
| HydroBASINS, HydroRIVERS | HydroSHEDS, © WWF | HydroSHEDS licence, notice in `data/hydrosheds-notice.txt` | 16 |
| Landslide reports | NASA COOLR (Global Landslide Catalog) | NASA permission, copy in `data/coolr-permission.txt` | 17, 18, 23 |
| IMERG Final V07, half-hourly | NASA GES DISC | CC0 | 17, 18, 23 |
| ETOPO1 relief | NOAA NCEI | free to use and redistribute | 19 to 21 |
| ComCat earthquakes, Slab2 | U.S. Geological Survey | public domain | 20, 21 |
| Coastlines | Natural Earth | public domain | maps |

The scripts that made the files are next to them in `data/` (`make_*.py`).

## Where the numbers come from

Every number in the chapters comes from a cell output in the same chapter or from a row of [`ledger.md`](ledger.md),
published as the sources page of the website. Each row says how a fact was measured, with which script and when, or
where and when it was read. The 44 design principles are in `figures/principles.yml`, published as Appendix A, each
backed by at least one ledger row that is CITED or MEASURED.

## Repository layout

| Path | What it holds |
|---|---|
| `en/`, `id/` | the chapters as executed notebooks, and the home pages, in English and Bahasa Indonesia |
| `tutorial.yml` | chapter titles, summaries, parts and order in both languages; menus and chapter tables are built from it |
| `ledger.md` | the source ledger |
| `data/` | the data of the chapters and the scripts that made them (`make_*.py`), with the data's own notices |
| `figures/` | `paper.mplstyle`, the house style; `figkit/`, the code the chapters share (sizes, palettes, maps, saving, the figure check, the set check, the submission report); `check_figure.py`; `principles.yml`; `journals.yml`, the five journals' requirements; `rationale/`, one reasons file per figure; `sets/`, the figure sets of Part VIII; `hero.py`, which draws the image above |
| `tools/` | the site tools (`site.py`, `prepare.py`, `check_site.py`, `check_size.py`) and `translations.py`, which says whether each translation is up to date |
| `environment.yml` | the conda environment of the chapters |
| `.github/workflows/` | `publish.yml`, which renders the chapters and publishes the site |
| `_quarto.yml`, `index.qmd`, `assets/` | the website, in the structure and style of [osgeo.id](https://osgeo.id/) |

The website is built by GitHub Actions with [Quarto](https://quarto.org/): the notebooks already hold their outputs,
so publishing runs no chapter. To build it yourself: `python tools/site.py render` (Quarto 1.11 or later; add
`--outside <folder>` when the repository sits in a cloud-synced folder), or `python tools/site.py preview` while
writing.

## Contributing

Corrections, new chapters and translations are welcome: see [CONTRIBUTING.md](CONTRIBUTING.md). Questions and
corrections: [issues](https://github.com/osgeoid/scientific-figures/issues).

## Licence and citation

Code under the [Mozilla Public License 2.0](LICENSE); text and figures under [CC BY 4.0](LICENSE-CONTENT.md). The data keep their
own terms, listed above and on the sources page. To cite the tutorial, use [CITATION.cff](CITATION.cff) ("Cite this
repository" on GitHub).

Maintained by Benny Istanto for OSGeo Indonesia.
