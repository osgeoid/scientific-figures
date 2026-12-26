"""Class colour maps used by the tutorial's maps, registered with matplotlib by name on import.

ColorBrewer colours are copied from ColorBrewer's scheme file (colorbrewer_schemes.js, Apache License 2.0,
ledger L47). Each map is a ListedColormap with exactly one colour per class, so a BoundaryNorm
with the same number of classes gives every class its scheme colour, no resampling.

    import figkit as fk
    cmap = fk.palettes.get("cb-YlGnBu-9")
    reversed_cmap = fk.palettes.get("cb-RdBu-10_r")   # blue to red
"""
from __future__ import annotations

import matplotlib as mpl
from matplotlib.colors import ListedColormap

SCHEMES = {
    # ColorBrewer Purples, 4 classes: sequential, flagged colour-blind safe (L47); lag in days (Chapter 16)
    "cb-Purples-4": ["#f2f0f7", "#cbc9e2", "#9e9ac8", "#6a51a3"],
    # ColorBrewer Greys, 5 classes: sequential, flagged colour-blind safe (L47); counts behind events (Chapter 18)
    "cb-Greys-5": ["#f7f7f7", "#cccccc", "#969696", "#636363", "#252525"],
    # ColorBrewer YlGnBu, 4 classes: sequential, flagged colour-blind safe (L47)
    "cb-YlGnBu-4": ["#ffffcc", "#a1dab4", "#41b6c4", "#225ea8"],
    # ColorBrewer YlGnBu, 9 classes: sequential, flagged colour-blind safe (L47)
    "cb-YlGnBu-9": ["#ffffd9", "#edf8b1", "#c7e9b4", "#7fcdbb", "#41b6c4", "#1d91c0", "#225ea8", "#253494",
                    "#081d58"],
    # ColorBrewer YlOrBr, 9 classes: sequential, flagged colour-blind safe (L135)
    "cb-YlOrBr-9": ["#ffffe5", "#fff7bc", "#fee391", "#fec44f", "#fe9929", "#ec7014", "#cc4c02", "#993404",
                    "#662506"],
    # ColorBrewer YlOrRd, 3 classes: sequential, flagged colour-blind safe (L47)
    "cb-YlOrRd-3": ["#ffeda0", "#feb24c", "#f03b20"],
    # ColorBrewer YlOrRd, 9 classes: sequential, flagged colour-blind safe (L47)
    "cb-YlOrRd-9": ["#ffffcc", "#ffeda0", "#fed976", "#feb24c", "#fd8d3c", "#fc4e2a", "#e31a1c", "#bd0026",
                    "#800026"],
    # ColorBrewer BrBG, 7 classes: diverging, flagged colour-blind safe (L47)
    "cb-BrBG-7": ["#8c510a", "#d8b365", "#f6e8c3", "#f5f5f5", "#c7eae5", "#5ab4ac", "#01665e"],
    # ColorBrewer BrBG, 10 classes: diverging with no middle class, flagged colour-blind safe (L47)
    "cb-BrBG-10": ["#543005", "#8c510a", "#bf812d", "#dfc27d", "#f6e8c3", "#c7eae5", "#80cdc1", "#35978f",
                   "#01665e", "#003c30"],
    # ColorBrewer RdBu, 10 classes: diverging with no middle class, flagged colour-blind safe (L47)
    "cb-RdBu-10": ["#67001f", "#b2182b", "#d6604d", "#f4a582", "#fddbc7", "#d1e5f0", "#92c5de", "#4393c3",
                   "#2166ac", "#053061"],
    # ColorBrewer Blues, 9 classes: sequential, flagged colour-blind safe (L47); copied from matplotlib's
    # ColorBrewer data (matplotlib/_cm.py, "Blues"), which reproduces the scheme file
    "cb-Blues-9": ["#f7fbff", "#deebf7", "#c6dbef", "#9ecae1", "#6baed6",
                   "#4292c6", "#2171b5", "#08519c", "#08306b"],
}


def get(name: str) -> ListedColormap:
    return mpl.colormaps[name]


for _name, _colours in SCHEMES.items():
    for _n, _c in ((_name, _colours), (_name + "_r", _colours[::-1])):     # _r: reversed, as in matplotlib
        if _n not in mpl.colormaps:
            mpl.colormaps.register(ListedColormap(_c, name=_n))
