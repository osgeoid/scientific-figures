"""figkit: the small toolkit behind every figure in this tutorial (Chapters 1 to 3).

    import sys; sys.path.insert(0, str(ROOT / "figures"))
    import figkit as fk

    fk.use_style()                                   # figures/paper.mplstyle
    fig, ax = fk.new_figure("single", height_mm=60)  # exactly 80 x 60 mm
    ...
    fk.save_figure(fig, "my-figure")                 # figures/out/my-figure.pdf, .png, .audit.json
    print(fk.check.report(fk.check.run("my-figure")))
    fk.show_reasons("my-figure")                     # the "Why this figure." box
"""
from . import check, colour, figset, palettes, reasons
from .style import MM, OUT, ROOT, journals, new_figure, panel_labels, profile, save_figure, use_style


def show_reasons(fig_id: str, lang: str = "en"):
    """Display the reasons box in a notebook (stored as Markdown output, so the website renders it)."""
    from IPython.display import Markdown, display
    display(Markdown(reasons.markdown(fig_id, lang)))


__all__ = ["check", "colour", "figset", "palettes", "reasons", "MM", "OUT", "ROOT", "journals", "new_figure", "panel_labels",
           "profile", "save_figure", "use_style", "show_reasons"]
