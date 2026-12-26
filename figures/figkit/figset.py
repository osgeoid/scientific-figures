"""The set check: the figures of one paper, read together (Chapter 22).

figkit.check tests each figure alone. A paper's figures are read side by side, so a colour that means rain in one
figure and lag in the next misleads although each figure passes. This module reads every colour each figure in a
set draws, straight from its saved PDF and audit, matches it with the meaning declared for it in
figures/sets/meanings.yml, and reports colours that carry two meanings.

    import figkit as fk
    print(fk.check.report(fk.figset.run("java-rain-landslides")))

A set is figures/sets/<name>.yml with a title and a list of figure ids. Greys and black (chroma C* below
NEUTRAL_CHROMA) are treated as neutral and carry no meaning in this check.
"""
from __future__ import annotations

import json
import re
import zlib
from pathlib import Path

import numpy as np
import yaml

from . import colour, palettes  # noqa: F401  (palettes registers the cb- colour maps)
from .check import CATEGORY_MIN_DE, Result
from .reasons import FIGURES
from .style import OUT, profile

SETS = FIGURES / "sets"
NEUTRAL_CHROMA = 5.0   # CIE C* below this counts as grey; a choice of this tutorial, not a published threshold
SAME_AS_MAP_DE = 3.0   # a drawn colour this close to a colour of the figure's own map belongs to that map


def load_set(name: str) -> dict:
    return yaml.safe_load((SETS / f"{name}.yml").read_text(encoding="utf-8"))


def meanings() -> dict:
    return yaml.safe_load((SETS / "meanings.yml").read_text(encoding="utf-8")) or {}


def pdf_colours(path: Path) -> list[str]:
    """Every RGB fill and stroke colour set in the page streams of a PDF saved by matplotlib."""
    data = Path(path).read_bytes()
    found = set()
    for m in re.finditer(rb"stream\r?\n(.*?)\r?\nendstream", data, re.S):
        try:
            s = zlib.decompress(m.group(1))
        except zlib.error:
            continue
        for r, g, b, _ in re.findall(rb"(?<![\d.])([\d.]+) ([\d.]+) ([\d.]+) (rg|RG)\b", s):
            found.add("#%02x%02x%02x" % tuple(round(float(v) * 255) for v in (r, g, b)))
    return sorted(found)


def family(map_name: str) -> str:
    """cb-YlOrRd-3, cb-YlOrRd-9 and cb-YlOrRd-9_r are one scheme: YlOrRd."""
    n = map_name.removeprefix("cb-").removesuffix("_r")
    return re.sub(r"-\d+$", "", n)


def _chroma(hexes) -> np.ndarray:
    lab = colour.to_lab(colour.as_rgb(list(hexes)))
    return np.hypot(lab[:, 1], lab[:, 2])


def _map_colours(name: str, audit_entry: dict) -> list[str]:
    from matplotlib.colors import to_hex
    cols = [to_hex(c) for c in colour.cmap_colours(name, 64)]
    return sorted(set(cols) | set(audit_entry.get("class_colours") or []))


def _min_de(a: list[str], b: list[str]) -> float:
    la, lb = colour.to_lab(colour.as_rgb(a)), colour.to_lab(colour.as_rgb(b))
    return float(np.linalg.norm(la[:, None] - lb[None], axis=-1).min())


def item(figure: str, key: str, meaning: str | None, colours: list[str] | None = None,
         swatches: list[str] | None = None) -> dict:
    """One colour map (by name) or one colour (a hex string) of a figure, with what it means. Use it to check
    colours before a figure is drawn, or colours a figure used to have."""
    if key.startswith("#"):
        return {"figure": figure, "kind": "colour", "key": key, "family": key, "colours": [key], "swatches": [key],
                "meaning": meaning}
    from matplotlib.colors import to_hex
    return {"figure": figure, "kind": "map", "key": key, "family": family(key),
            "colours": colours or _map_colours(key, {}), "meaning": meaning,
            "swatches": swatches or [to_hex(c) for c in colour.cmap_colours(key, 9)]}


def by_meaning(items: list[dict]) -> dict:
    """Meaning -> {"maps": one list of swatches per colour scheme (its classes, or 9 samples), "colours": the
    single colours drawn for it, darkest first, and "figures": the figures that draw it}."""
    out = {}
    for x in items:
        e = out.setdefault(x["meaning"], {"maps": [], "colours": [], "figures": [], "_fam": set()})
        if x["kind"] == "map" and x["family"] not in e["_fam"]:
            e["_fam"].add(x["family"])
            e["maps"].append(x["swatches"])
        elif x["kind"] == "colour" and x["key"] not in e["colours"]:
            e["colours"].append(x["key"])
        if x["figure"] not in e["figures"]:
            e["figures"].append(x["figure"])
    for e in out.values():
        del e["_fam"]
        if e["colours"]:
            e["colours"] = [e["colours"][i] for i in np.argsort(colour.lightness(e["colours"]))]
    return out


def meaning_pairs(cf: list[dict]) -> list[dict]:
    """Conflicts grouped by the two meanings involved: how many item pairs, and the smallest difference."""
    out = {}
    for c in cf:
        k = tuple(sorted([c["a"]["meaning"], c["b"]["meaning"]]))
        e = out.setdefault(k, {"meanings": k, "pairs": 0, "smallest_de": None, "same_scheme": False})
        e["pairs"] += 1
        if c["de"] is None:
            e["same_scheme"] = True
            e["smallest_de"] = 0.0 if e["smallest_de"] is None else min(e["smallest_de"], 0.0)
        else:
            e["smallest_de"] = c["de"] if e["smallest_de"] is None else min(e["smallest_de"], c["de"])
    return sorted(out.values(), key=lambda e: e["smallest_de"])


def inventory(name: str) -> list[dict]:
    """One entry per colour map and per loose colour drawn in the set's figures, with its declared meaning.
    Neutral maps and colours are left out."""
    s, mean = load_set(name), meanings()
    items = []
    for fig_id in s["figures"]:
        a = json.loads((OUT / f"{fig_id}.audit.json").read_text(encoding="utf-8"))
        declared = {str(k).lower(): v for k, v in (mean.get(fig_id) or {}).items()}
        map_cols = []
        for cm in a["colour_maps"]:
            cols = _map_colours(cm["name"], cm)
            map_cols += cols
            if _chroma(cols).max() < NEUTRAL_CHROMA:
                continue
            items.append(item(fig_id, cm["name"], declared.get(cm["name"].lower()), cols, cm.get("class_colours")))
        # vector colours from the PDF, plus mark colours the audit saw (marks drawn rasterized are not in the PDF)
        drawn = sorted(set(pdf_colours(OUT / f"{fig_id}.pdf")) | set(a["mark_colours"]))
        drawn = [h for h in drawn if h not in a["axes_backgrounds"]]
        drawn = [h for h, c in zip(drawn, _chroma(drawn)) if c >= NEUTRAL_CHROMA] if drawn else []
        for h in drawn:
            if map_cols and _min_de([h], map_cols) < SAME_AS_MAP_DE:
                continue
            items.append(item(fig_id, h, declared.get(h)))
    return items


def conflicts(items: list[dict]) -> list[dict]:
    """Pairs of items from different figures, or the same figure, that look alike but mean different things."""
    out = []
    for i, x in enumerate(items):
        for y in items[i + 1:]:
            if not x["meaning"] or not y["meaning"] or x["meaning"].lower() == y["meaning"].lower():
                continue
            if x["kind"] == y["kind"] == "map":
                alike, how = x["family"] == y["family"], f"same scheme, {x['family']}"
                de = None
            else:
                de = _min_de(x["colours"], y["colours"])
                alike, how = de < CATEGORY_MIN_DE, f"CIE76 difference {de:.1f}"
            if alike:
                out.append({"a": x, "b": y, "how": how, "de": de})
    return out


def run(name: str) -> list[Result]:
    s = load_set(name)
    items = inventory(name)
    res = []
    missing = [f"{x['figure']}: {x['key']}" for x in items if not x["meaning"]]
    res.append(Result("meanings declared", not missing,
                      f"{len(items)} colour maps and colours in {len(s['figures'])} figures"
                      + (f"; no meaning for {', '.join(missing)}" if missing else "; every one has a meaning"),
                      ["D25"]))
    cf = conflicts(items)
    res.append(Result("one colour, one meaning", not cf,
                      "no colour carries two meanings" if not cf else "; ".join(
                          f"{c['a']['key']} ({c['a']['figure']}) = {c['a']['meaning']} but "
                          f"{c['b']['key']} ({c['b']['figure']}) = {c['b']['meaning']}, {c['how']}" for c in cf),
                      ["D25"]))
    by_meaning = {}
    for x in items:
        if x["kind"] == "map" and x["meaning"]:
            by_meaning.setdefault(x["meaning"].lower(), set()).add(x["family"])
    two = {m: f for m, f in by_meaning.items() if len(f) > 1}
    res.append(Result("one meaning, one scheme", not two,
                      "each meaning drawn with one colour scheme" if not two else "; ".join(
                          f"{m}: {', '.join(sorted(f))}" for m, f in two.items()), ["D25"]))
    return res


# --- One set, several journals (Chapter 23) -------------------------------------------------------------------

def panel_label_test(fig_id: str, journal: str) -> Result:
    """Do the panel labels follow the journal's style: "a" or "(a)", and the size it states? figkit.check does not
    test this, so a figure with "a" passes a journal that asks for "(a)"."""
    a = json.loads((OUT / f"{fig_id}.audit.json").read_text(encoding="utf-8"))
    labels = [t for t in a["texts"] if t["panel_label"]]
    spec = profile(journal).get("panel_label")
    if not labels:
        return Result("panel label style", True, "no panel labels (one panel)", ["D35"])
    if not spec:
        return Result("panel label style", True, "the journal states no style", ["D35"])
    pat = r"\([a-z]\)" if spec["format"] == "(a)" else r"[a-z]"
    bad = [t["text"] for t in labels if not re.fullmatch(pat, t["text"])]
    size = spec.get("size_pt")
    off = [t["text"] for t in labels if size and abs(t["size_pt"] - size) > 0.05]
    ok = not bad and not off
    detail = f"{len(labels)} labels, e.g. {labels[0]['text']!r} at {labels[0]['size_pt']:g} pt; journal: {spec['format']!r}"
    detail += f" at {size} pt" if size else ""
    return Result("panel label style", ok, detail, ["D35"])


def run_journal(name: str, journal: str) -> dict:
    """Every figure of a set checked against one journal: figkit.check.run with the journal swapped in, plus the
    panel label test. Returns figure id -> list of results."""
    from . import check
    return {f: check.run(f, journal=journal) + [panel_label_test(f, journal)] for f in load_set(name)["figures"]}


def scaled(fig_id: str, journal: str) -> dict:
    """What scaling the saved file to the journal's width for the same column would do: every length, text size and
    line width is multiplied by the same factor. Measured from the audit; nothing is redrawn."""
    from . import reasons as rs
    a = json.loads((OUT / f"{fig_id}.audit.json").read_text(encoding="utf-8"))
    col = rs.load(fig_id)["layout"]["width"]
    spec, house = profile(journal), profile("house")
    w0, h0 = a["size_mm"]
    target = (spec.get("widths_mm") or {}).get(col) if isinstance(col, str) else None
    f = target / w0 if target else 1.0
    body = [t["size_pt"] for t in a["texts"] if not t["panel_label"]]
    allt = [t["size_pt"] for t in a["texts"]]
    out = {"figure": fig_id, "column": col, "factor": round(f, 3), "width_mm": round(w0 * f, 1),
           "height_mm": round(h0 * f, 1), "smallest_text_pt": round(min(allt) * f, 2),
           "largest_body_text_pt": round(max(body) * f, 2) if body else None,
           "thinnest_line_pt": round(min(a["line_widths_pt"]) * f, 2) if a["line_widths_pt"] else None}
    fails = []
    if spec.get("min_font_pt") and out["smallest_text_pt"] < spec["min_font_pt"]:
        fails.append("text below the minimum")
    if spec.get("max_font_pt") and body and out["largest_body_text_pt"] > spec["max_font_pt"]:
        fails.append("text above the maximum")
    if spec.get("min_line_pt") and out["thinnest_line_pt"] is not None and out["thinnest_line_pt"] < spec["min_line_pt"]:
        fails.append("line below the minimum")
    lab = [t["size_pt"] * f for t in a["texts"] if t["panel_label"]]
    want = (spec.get("panel_label") or {}).get("size_pt")
    if lab and want and any(abs(s - want) > 0.05 for s in lab):
        fails.append(f"panel labels {lab[0]:.2f} pt, not {want} pt")
    if out["height_mm"] > (spec.get("max_height_mm") or house["max_height_mm"]):
        fails.append("taller than the page allows")
    out["fails"] = "; ".join(fails) or "none"
    return out


# --- Before you submit (Chapter 24) ---------------------------------------------------------------------------

def caption_panels(caption: str) -> set[str]:
    """Panel letters a caption names: (a), (a, b), (b-h), (b to h), and "(a) January to (l) December"."""
    found = set()
    for g in re.findall(r"\(([a-z](?:\s*(?:,|-|to)\s*[a-z])*)\)", caption):
        for m in re.finditer(r"([a-z])\s*(?:-|to)\s*([a-z])", g):
            found |= {chr(c) for c in range(ord(m.group(1)), ord(m.group(2)) + 1)}
        found |= set(re.findall(r"\b[a-z]\b", g)) - {"to"}
    for a, b in re.findall(r"\(([a-z])\)[^()]{0,40}?\bto \(([a-z])\)", caption):
        found |= {chr(c) for c in range(ord(a), ord(b) + 1)}
    return found


def caption_test(fig_id: str) -> Result:
    """D36: a figure has a caption, and a caption names every panel the figure labels."""
    from . import reasons as rs
    a = json.loads((OUT / f"{fig_id}.audit.json").read_text(encoding="utf-8"))
    cap = (rs.load(fig_id).get("caption") or "").strip()
    labels = sorted({t["text"].strip("()") for t in a["texts"] if t["panel_label"]})
    missing = [x for x in labels if x not in caption_panels(cap)]
    ok = bool(cap) and not missing
    detail = f"{len(cap.split())} words; " + (f"names all {len(labels)} panels" if labels and not missing else
                                              "one panel" if not labels else f"panels not named: {', '.join(missing)}")
    return Result("caption", ok, detail if cap else "no caption", ["D36"])


def submission(name: str, journal: str) -> dict:
    """Everything to check before a paper's figures go to a journal, in one Markdown file: each figure against the
    journal (figkit.check, panel label style, caption), the set check, and each figure's caption, message, design
    decisions and sources. Writes figures/out/<set>-<journal>.md and returns its path, the text and what failed."""
    from . import reasons as rs
    s, spec = load_set(name), profile(journal)
    per = run_journal(name, journal)
    for f in per:
        per[f].append(caption_test(f))
    set_res = run(name)
    led = rs.ledger_status()
    jname = spec.get("name", journal)
    lines = [f"# Figures for \"{s['title']}\": {jname}", "",
             f"{len(s['figures'])} figures, checked against {jname} (ledger {', '.join(spec.get('ledger') or [])}) "
             "with figkit.check, the panel label and caption tests, and the set check of Chapter 22.", "",
             "| Figure | Id | Tests passed | Failed |", "|---|---|---|---|"]
    failed = {}
    for i, (f, rr) in enumerate(per.items(), 1):
        bad = [r.test for r in rr if not r.passed]
        if bad:
            failed[f] = bad
        lines.append(f"| {i} | `{f}` | {len(rr) - len(bad)} of {len(rr)} | {', '.join(bad) or '-'} |")
    lines += ["", "**The set.** " + "; ".join(f"{r.test}: {'passes' if r.passed else 'FAILS'}" for r in set_res), ""]
    if not all(r.passed for r in set_res):
        failed["(set)"] = [r.test for r in set_res if not r.passed]
    for i, f in enumerate(s["figures"], 1):
        r = rs.load(f)
        lines += [f"## Figure {i}: `{f}` (Chapter {r['chapter']})", "",
                  f"**Caption.** {' '.join(r['caption'].split())}", "", f"**Message.** {r['message']}", ""]
        bad = [x for x in per[f] if not x.passed]
        lines.append("**Checks.** " + ("all pass" if not bad else "; ".join(f"{x.test}: {x.detail}" for x in bad)))
        lines += ["", "**Design decisions.**", ""]
        for d in r["decisions"]:
            lines.append(f"- {d['aspect']}: {d['choice']} ({', '.join(d['principles'])})")
        rows = sorted({l for d in r["data"] for l in (d.get("ledger") or [])}, key=lambda x: int(x[1:]))
        lines += ["", "**Sources.** " + (", ".join(f"{l} ({led.get(l, '?')})" for l in rows) or "measured in the chapter"),
                  ""]
    text = "\n".join(lines)
    path = OUT / f"{name}-{journal}.md"
    path.write_text(text, encoding="utf-8")
    return {"path": path, "text": text, "failed": failed}
