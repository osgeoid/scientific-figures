"""Figures at journal size: the house style, new figures in millimetres, panel labels, saving, and the audit
that records what was drawn (text sizes, line widths, colours) for the figure check."""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import yaml
from matplotlib.colors import to_hex, to_rgba

from . import colour

FIGURES = Path(__file__).resolve().parents[1]
ROOT = FIGURES.parent
OUT = FIGURES / "out"
MM = 1 / 25.4            # inches per millimetre
PT_PER_MM = 72 / 25.4


def journals() -> dict:
    data = yaml.safe_load((FIGURES / "journals.yml").read_text(encoding="utf-8"))
    return {**data["journals"], "house": data["house"]}


def profile(journal: str = "house") -> dict:
    return journals()[journal]


def guard_fonts(families=None) -> list[str]:
    """Stop fonts that only claim a house family's name from standing in for it.

    Some decorative fonts list a common family such as "Arial" among their names; matplotlib may then pick
    them for "Arial" (seen on the machine this tutorial was written on). A font is kept under a family name
    only if that is also the family name in the font file itself. Returns the files set aside."""
    from matplotlib import font_manager as fm, ft2font
    families = set(families or profile("house")["fonts"])
    keep, dropped = [], []
    for f in fm.fontManager.ttflist:
        if f.name in families:
            try:
                real = ft2font.FT2Font(f.fname).family_name
            except Exception:
                real = f.name
            if real != f.name:
                dropped.append(Path(f.fname).name)
                continue
        keep.append(f)
    if dropped:
        fm.fontManager.ttflist = keep
        fm.fontManager._findfont_cached.cache_clear()
    return dropped


def use_style() -> None:
    """Apply figures/paper.mplstyle (and reset anything set before)."""
    mpl.rcdefaults()
    plt.style.use(FIGURES / "paper.mplstyle")
    guard_fonts()


def width_mm(width: str | float, journal: str = "house") -> float:
    if isinstance(width, (int, float)):
        return float(width)
    w = (profile(journal).get("widths_mm") or {}).get(width)
    if w is None:
        raise ValueError(f"{journal} states no '{width}' width; give the width in mm")
    return float(w)


def new_figure(width: str | float = "single", height_mm: float = 60, journal: str = "house", **subplots):
    """A figure of exactly width x height mm. width: 'single', 'double' or a number in mm."""
    w = width_mm(width, journal)
    fig, axes = plt.subplots(figsize=(w * MM, height_mm * MM), **subplots)
    return fig, axes


def panel_labels(axes, journal: str = "house", start: int = 0) -> None:
    """Label panels a, b, c (or (a), (b) for Copernicus) at the top left of each axes."""
    spec = profile(journal).get("panel_label") or profile("house")["panel_label"]
    size = spec.get("size_pt") or mpl.rcParams["font.size"]
    weight = "bold" if spec.get("bold") else "normal"
    for i, ax in enumerate(np.ravel(axes)):
        letter = chr(ord("a") + start + i)
        text = f"({letter})" if spec["format"] == "(a)" else letter
        t = ax.set_title(text, loc="left", fontsize=size, fontweight=weight)
        t.set_gid("panel-label")


def audit(fig) -> dict:
    """Measure what the figure draws: size, every text (size, contrast with its background), every line
    width, the colour maps used, the colours of plotted marks, and bars that do not start at their baseline."""
    fig.canvas.draw()
    fig_bg = fig.get_facecolor()
    out = {"size_mm": [round(v / MM, 2) for v in fig.get_size_inches()],
           "texts": [], "line_widths_pt": [], "colour_maps": [], "mark_colours": [], "bars": []}

    for t in fig.findobj(mpl.text.Text):
        s = t.get_text().strip()
        if not s or not t.get_visible():
            continue
        if t.axes is not None and not t.axes.get_visible():
            continue
        # tick labels outside the view are kept but not drawn
        bbox = t.get_window_extent()
        if bbox.width == 0 or bbox.height == 0:
            continue
        fbox = fig.bbox
        if bbox.x1 < fbox.x0 or bbox.x0 > fbox.x1 or bbox.y1 < fbox.y0 or bbox.y0 > fbox.y1:
            continue
        bg = t.axes.get_facecolor() if (t.axes is not None and t.get_transform() != fig.transFigure) else fig_bg
        if t.get_bbox_patch() is not None:
            bg = t.get_bbox_patch().get_facecolor()
        out["texts"].append({"text": s[:40], "size_pt": float(t.get_fontsize()),
                             "colour": to_hex(t.get_color()), "background": to_hex(bg),
                             "contrast": round(colour.contrast_ratio(t.get_color(), bg), 2),
                             "panel_label": t.get_gid() == "panel-label"})

    widths = []
    for ln in fig.findobj(mpl.lines.Line2D):
        if not ln.get_visible() or (ln.axes is not None and not ln.axes.get_visible()):
            continue
        if ln.get_linestyle() not in ("None", "none", " ", "") and ln.get_linewidth() > 0 and len(ln.get_xdata()):
            widths.append(ln.get_linewidth())
        if ln.get_marker() not in (None, "None", "none", "", " ") and ln.get_markeredgewidth() > 0 \
                and ln.get_markersize() > 0:
            widths.append(ln.get_markeredgewidth())
    for p in fig.findobj(mpl.patches.Patch):
        if p.get_visible() and p.get_linewidth() > 0 and to_rgba(p.get_edgecolor())[3] > 0 and p is not fig.patch:
            widths.append(p.get_linewidth())
    for c in fig.findobj(mpl.collections.Collection):
        if not c.get_visible() or not len(c.get_paths()):      # e.g. the empty dividers of a colour bar
            continue
        ec = c.get_edgecolor()
        if len(ec) and np.max(np.asarray(ec)[:, 3]) > 0:
            widths += [w for w in np.atleast_1d(c.get_linewidths()) if w > 0]
    out["line_widths_pt"] = sorted({round(float(w), 3) for w in widths})

    seen = set()
    for a in fig.findobj(lambda x: isinstance(x, mpl.cm.ScalarMappable)):
        if not getattr(a, "get_visible", lambda: True)() or a.get_array() is None:
            continue
        if isinstance(a, mpl.colorbar.Colorbar):
            continue
        if isinstance(a, mpl.image.AxesImage) and np.ndim(a.get_array()) == 3:
            continue                                  # an RGB image maps no data to colour; its maps are declared by colour bars
        name = a.get_cmap().name
        norm = a.norm
        key = (name, type(norm).__name__)
        if key in seen:
            continue
        seen.add(key)
        entry = {"name": name, "norm": type(norm).__name__,
                 "vmin": None if norm.vmin is None else float(norm.vmin),
                 "vmax": None if norm.vmax is None else float(norm.vmax)}
        if isinstance(norm, mpl.colors.BoundaryNorm):
            entry["classes"] = int(norm.Ncmap if hasattr(norm, "Ncmap") else norm.N - 1)
            entry["class_colours"] = [to_hex(c) for c in a.get_cmap()(np.linspace(0, 1, norm.N - 1))]
        out["colour_maps"].append(entry)

    marks = set()
    for ax in fig.axes:
        for ln in ax.get_lines():
            if ln.get_visible() and len(ln.get_xdata()):
                marks.add(to_hex(ln.get_color()))
        for c in ax.collections:
            if c.get_visible() and c.get_array() is None and isinstance(c, mpl.collections.PathCollection):
                for fc in np.atleast_2d(c.get_facecolor()):
                    if fc[3] > 0:
                        marks.add(to_hex(fc))
        for cont in ax.containers:
            if isinstance(cont, mpl.container.BarContainer):
                for r in cont.patches:
                    marks.add(to_hex(r.get_facecolor()))
                horizontal = cont.orientation == "horizontal"
                scale = ax.get_xscale() if horizontal else ax.get_yscale()
                base = 1.0 if scale == "log" else 0.0
                starts = [r.get_x() if horizontal else r.get_y() for r in cont.patches]
                lim = ax.get_xlim() if horizontal else ax.get_ylim()
                out["bars"].append({"axes": ax.get_label() or str(fig.axes.index(ax)), "baseline": base,
                                    "starts_at_baseline": bool(np.allclose(starts, base)),
                                    "axis_includes_baseline": bool(min(lim) <= base <= max(lim))})
    out["mark_colours"] = sorted(marks)
    out["axes_backgrounds"] = sorted({to_hex(ax.get_facecolor()) for ax in fig.axes if ax.get_visible()})
    return out


def _fonts_used(fig) -> list[str]:
    """The font files the figure's text resolves to, with the family named inside each file."""
    from matplotlib import ft2font
    out = set()
    for t in fig.findobj(mpl.text.Text):
        if t.get_text().strip():
            path = mpl.font_manager.findfont(t.get_fontproperties())
            out.add(f"{ft2font.FT2Font(path).family_name} ({Path(path).name})")
    return sorted(out)


def save_figure(fig, fig_id: str, journal: str = "house") -> dict:
    """Save figures/out/<id>.pdf (vector, fonts embedded) and <id>.png (at the journal's raster resolution,
    at least 300 dpi), and the audit as <id>.audit.json. Returns the audit."""
    OUT.mkdir(parents=True, exist_ok=True)
    dpi = max(int(profile(journal).get("raster_dpi") or 300), 300)
    record = audit(fig)
    record.update(id=fig_id, journal=journal, png_dpi=dpi,
                  rc={k: mpl.rcParams[k] for k in ("pdf.fonttype", "font.family", "savefig.bbox")},
                  fonts_used=_fonts_used(fig))
    fig.savefig(OUT / f"{fig_id}.pdf")
    fig.savefig(OUT / f"{fig_id}.png", dpi=dpi)
    (OUT / f"{fig_id}.audit.json").write_text(json.dumps(record, indent=1, default=str), encoding="utf-8")
    return record
