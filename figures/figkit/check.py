"""The figure check: measures a saved figure against its journal's specification and its reasons file.

Each test names the principle it measures (figures/principles.yml). A figure passes when every test passes.
Run from the command line with figures/check_figure.py, or call run() in a notebook."""
from __future__ import annotations

import json
import re
import zlib
from dataclasses import dataclass, field

import numpy as np

from . import colour, reasons
from .style import OUT, PT_PER_MM, profile

# House thresholds that no source fixes; stated here so a reader can change them.
CATEGORY_MIN_DE = 10.0      # smallest CIE76 difference between category colours, in every simulated view
LINE_CONTRAST = 3.0         # WCAG 1.4.11 for graphical parts (ledger L54)
TEXT_CONTRAST = 4.5         # WCAG 1.4.3 for text (ledger L54)
SIZE_TOLERANCE_MM = 0.5


@dataclass
class Result:
    test: str
    passed: bool
    detail: str
    principles: list = field(default_factory=list)


def pdf_info(data: bytes) -> dict:
    m = re.search(rb"/MediaBox\s*\[\s*([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)\s*\]", data)
    w = h = None
    if m:
        x0, y0, x1, y1 = (float(v) for v in m.groups())
        w, h = (x1 - x0) / PT_PER_MM, (y1 - y0) / PT_PER_MM
    # Font objects may sit inside compressed object streams; search the decompressed streams too.
    blobs = [data]
    for s in re.finditer(rb"stream\r?\n(.*?)\r?\nendstream", data, re.S):
        try:
            blobs.append(zlib.decompress(s.group(1)))
        except zlib.error:
            pass
    allbytes = b"\n".join(blobs)
    return {"width_mm": w, "height_mm": h,
            "type3": len(re.findall(rb"/Subtype\s*/Type3", allbytes)),
            "descriptors": len(re.findall(rb"/Type\s*/FontDescriptor", allbytes)),
            "embedded": len(re.findall(rb"/FontFile[23]?\b", allbytes))}


def run(fig_id: str, layout: dict | None = None, journal: str | None = None) -> list[Result]:
    """Check a saved figure. Without a reasons file the reasons test fails, and the measurable tests still
    run against `layout` (default: house profile, single column, any height up to the maximum). `journal`
    checks the figure against another journal than the one its reasons file names (Chapter 23)."""
    results: list[Result] = []
    try:
        r = reasons.load(fig_id)
        probs = reasons.problems(r)
        results.append(Result("reasons file", not probs, "complete" if not probs else "; ".join(probs), ["rule 8"]))
    except FileNotFoundError as e:
        results.append(Result("reasons file", False, str(e), ["rule 8"]))
        r = {"layout": {"journal": "house", "width": "single", "height_mm": None, **(layout or {})},
             "colour_maps": []}

    journal = journal or (r.get("layout") or {}).get("journal", "house")
    spec = profile(journal)
    house = profile("house")
    pdf, png, aud = OUT / f"{fig_id}.pdf", OUT / f"{fig_id}.png", OUT / f"{fig_id}.audit.json"
    if not (pdf.exists() and aud.exists()):
        results.append(Result("saved figure", False, f"save it first with save_figure(fig, '{fig_id}')"))
        return results
    a = json.loads(aud.read_text(encoding="utf-8"))
    info = pdf_info(pdf.read_bytes())

    # D32 size
    lay = r["layout"]
    want = (spec.get("widths_mm") or {}).get(lay["width"]) if isinstance(lay["width"], str) else lay["width"]
    if want is None and spec.get("min_width_mm"):
        want_txt, ok_w = f">= {spec['min_width_mm']} mm", info["width_mm"] >= spec["min_width_mm"] - SIZE_TOLERANCE_MM
    elif want is None:
        want_txt, ok_w = "no width stated by the journal", True
    else:
        want_txt, ok_w = f"{want} mm ({lay['width']})", abs(info["width_mm"] - want) <= SIZE_TOLERANCE_MM
    max_h = spec.get("max_height_mm") or house["max_height_mm"]
    ok_h = info["height_mm"] <= max_h + SIZE_TOLERANCE_MM and (
        lay.get("height_mm") is None or abs(info["height_mm"] - lay["height_mm"]) <= SIZE_TOLERANCE_MM)
    h_txt = f"height wanted {lay['height_mm']} mm, at most {max_h} mm" if lay.get("height_mm") else f"height at most {max_h} mm"
    results.append(Result("size", ok_w and ok_h,
                          f"{info['width_mm']:.1f} x {info['height_mm']:.1f} mm; width wanted {want_txt}; {h_txt}",
                          ["D32"]))

    # D33 type size
    sizes = [t["size_pt"] for t in a["texts"]]
    body = [t["size_pt"] for t in a["texts"] if not t["panel_label"]]
    min_pt = spec.get("min_font_pt") or house["min_font_pt"]
    max_pt = spec.get("max_font_pt")
    ok = bool(sizes) and min(sizes) >= min_pt and (max_pt is None or not body or max(body) <= max_pt)
    small = sorted({t["text"] for t in a["texts"] if t["size_pt"] < min_pt})[:5]
    results.append(Result("type size", ok, f"{min(sizes):g} to {max(sizes):g} pt; journal minimum {min_pt} pt"
                          + (f", maximum {max_pt} pt" if max_pt else "")
                          + (f"; too small: {small}" if small else ""), ["D33"]))

    # D41 line width
    lw = a["line_widths_pt"]
    min_lw = spec.get("min_line_pt") or house["min_line_pt"]
    results.append(Result("line width", not lw or min(lw) >= min_lw,
                          (f"thinnest {min(lw)} pt" if lw else "no lines drawn") + f"; minimum {min_lw} pt", ["D41"]))

    # D34 vector output, fonts embedded
    ok = info["type3"] == 0 and info["descriptors"] > 0 and info["embedded"] >= info["descriptors"]
    results.append(Result("fonts embedded", ok, f"{info['descriptors']} fonts, {info['embedded']} embedded as "
                          f"font files, {info['type3']} Type 3; fonts used: {', '.join(a.get('fonts_used', []))}",
                          ["D34"]))

    # D33 one family, from the journal's list (or the house fallbacks)
    allowed = set(spec.get("fonts") or []) | set(house["fonts"]) | {"sans-serif"}
    fams = sorted({f.split(" (")[0] for f in a.get("fonts_used", [])})
    results.append(Result("font family", len(fams) == 1 and fams[0] in allowed,
                          f"{', '.join(fams) or 'none'}; allowed: {', '.join(sorted(allowed - {'sans-serif'}))}",
                          ["D33"]))

    # Raster resolution and file size
    dpi = spec.get("raster_dpi") or house["raster_dpi"]
    results.append(Result("raster resolution", a["png_dpi"] >= dpi, f"PNG at {a['png_dpi']} dpi; journal asks {dpi}",
                          ["D34"]))
    mb = pdf.stat().st_size / 1e6
    lim = spec.get("max_file_mb") or house["max_file_mb"]
    results.append(Result("file size", mb <= lim, f"PDF {mb:.2f} MB; limit {lim} MB", ["D34"]))

    # D13, D14, D15, D17, D19 colour maps: every map drawn is declared, and passes the rule for its kind
    declared = {c["name"]: c for c in (r.get("colour_maps") or [])}
    for cm in a["colour_maps"]:
        d = declared.get(cm["name"])
        if d is None:
            results.append(Result(f"colour map {cm['name']}", False, "drawn but not declared in the reasons file",
                                  ["D15"]))
            continue
        res = colour.assess_cmap(cm["name"], d["kind"])
        bad = [v for v, x in res["views"].items() if not x["passed"]]
        n = res["views"]["normal"]
        detail = f"{d['kind']}; L* {n['L_start']} to {n['L_end']} (range {n['L_min']}-{n['L_max']})"
        if "worst_reversal" in n:
            detail += f", worst reversal {n['worst_reversal']} L*"
        if bad:
            detail += f"; fails in: {', '.join(bad)}"
        passed = res["passed"]
        if d.get("counterexample"):
            # shown on purpose as a failure: the test must fail for the figure to make its point
            detail = "counterexample, expected to fail: " + detail + ("" if not passed else "; BUT IT PASSES")
            passed = not passed
        results.append(Result(f"colour map {cm['name']}", passed, detail, ["D13", "D14", "D15", "D19"]))
    for name in declared:
        if name not in {c["name"] for c in a["colour_maps"]}:
            results.append(Result(f"colour map {name}", False, "declared but not drawn", ["D15"]))

    # D19, D20 category colours under simulated colour vision deficiency
    marks = [c for c in a["mark_colours"] if c not in a["axes_backgrounds"]]
    if len(marks) > 1:
        worst = {}
        for view in ("normal",) + colour.CVD_KINDS:
            rgb = colour.as_rgb(marks)
            if view != "normal":
                rgb = colour.simulate_cvd(rgb, view)
            lab = colour.to_lab(rgb)
            dd = np.linalg.norm(lab[:, None] - lab[None], axis=-1)
            dd[np.eye(len(marks), dtype=bool)] = np.inf
            worst[view] = round(float(dd.min()), 1)
        results.append(Result("category colours", min(worst.values()) >= CATEGORY_MIN_DE,
                              f"smallest CIE76 difference: " + ", ".join(f"{k} {v}" for k, v in worst.items())
                              + f"; house minimum {CATEGORY_MIN_DE}", ["D19", "D20"]))

    # D42 contrast: text against its background, plotted marks against the axes background
    low = [t for t in a["texts"] if t["contrast"] < TEXT_CONTRAST]
    tmin = min((t["contrast"] for t in a["texts"]), default=21)
    detail = f"lowest text contrast {tmin:.1f}:1 (minimum {TEXT_CONTRAST}:1)"
    ok = not low
    if marks and a["axes_backgrounds"]:
        mc = min(colour.contrast_ratio(m, bg) for m in marks for bg in a["axes_backgrounds"])
        detail += f"; lowest mark contrast {mc:.1f}:1 (minimum {LINE_CONTRAST}:1)"
        ok = ok and mc >= LINE_CONTRAST
    results.append(Result("contrast", ok, detail, ["D42"]))

    # D9 bars start at their baseline
    if a["bars"]:
        bad = [b for b in a["bars"] if not (b["starts_at_baseline"] and b["axis_includes_baseline"])]
        results.append(Result("bar baseline", not bad,
                              "all bars start at 0 (1 on log axes)" if not bad else f"{len(bad)} bar groups do not",
                              ["D9"]))
    return results


def report(results: list[Result]) -> str:
    w = max(len(x.test) for x in results)
    lines = [f"{'PASS' if x.passed else 'FAIL'}  {x.test:<{w}}  {x.detail}"
             + (f"  [{', '.join(x.principles)}]" if x.principles else "") for x in results]
    n_fail = sum(not x.passed for x in results)
    lines.append(f"{'passed' if not n_fail else 'FAILED'}: {len(results) - n_fail} of {len(results)} tests")
    return "\n".join(lines)


def simulate_previews(fig_id: str) -> dict:
    """Write <id>-protan.png, -deutan.png, -tritan.png and -grey.png next to the figure; return their paths."""
    import matplotlib.image as mpimg
    src = OUT / f"{fig_id}.png"
    img = mpimg.imread(src)[..., :3]
    paths = {}
    for view in colour.CVD_KINDS:
        p = OUT / f"{fig_id}-{view}.png"
        mpimg.imsave(p, np.clip(colour.simulate_cvd(img, view), 0, 1))
        paths[view] = p
    L = colour.to_lab(img)[..., 0] / 100
    p = OUT / f"{fig_id}-grey.png"
    mpimg.imsave(p, np.clip(np.dstack([L, L, L]), 0, 1))
    paths["grey"] = p
    return paths
