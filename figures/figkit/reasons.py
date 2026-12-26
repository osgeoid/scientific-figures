"""The reasons file of a figure (figures/rationale/<id>.yml): loading, validating, and the "Why this figure."
box shown under the figure in its chapter.

A reasons file records, for one figure, the question it answers, what the reader should see first, where
its data come from, every design decision with its reason and principle, the forms considered and
rejected, the colour maps it uses, and its size. See Chapter 3."""
from __future__ import annotations

import re
from pathlib import Path

import yaml

FIGURES = Path(__file__).resolve().parents[1]
ROOT = FIGURES.parent
RATIONALE = FIGURES / "rationale"

REQUIRED = ("id", "chapter", "kind", "question", "message", "caption", "data", "decisions", "alternatives",
            "colour_maps", "layout")
ASPECTS = {"chart": {"form", "axes", "colour", "layout"},
           "map": {"form", "projection", "colour", "layout"},
           "image": {"form", "colour", "layout"},
           "diagram": {"form", "colour", "layout"}}
CMAP_KINDS = {"sequential", "diverging", "cyclic", "qualitative"}


def load(fig_id: str) -> dict:
    path = RATIONALE / f"{fig_id}.yml"
    if not path.exists():
        raise FileNotFoundError(f"no reasons file: {path.relative_to(ROOT).as_posix()}")
    return yaml.safe_load(path.read_text(encoding="utf-8")) or {}


def principles() -> dict:
    data = yaml.safe_load((FIGURES / "principles.yml").read_text(encoding="utf-8"))
    return {p["id"]: p for p in data["principles"]}


def ledger_status() -> dict:
    out = {}
    path = ROOT / "ledger.md"
    for line in path.read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in line.split("|")]
        if len(cells) > 4 and re.fullmatch(r"L\d+", cells[1]):
            out[cells[1]] = cells[3].split(" ")[0]
    return out


def usable(status: str) -> bool:
    return status in ("CITED", "MEASURED")


def problems(r: dict) -> list[str]:
    """Everything that makes a reasons file incomplete. An empty list means it is complete."""
    out = []
    for key in REQUIRED:
        if key not in r or r[key] in (None, ""):
            out.append(f"missing field: {key}")
    if out:
        return out
    ps, led = principles(), ledger_status()

    def check_refs(where: str, item: dict) -> None:
        for p in item.get("principles") or []:
            if p not in ps:
                out.append(f"{where}: unknown principle {p}")
            elif not any(usable(led.get(l, "")) for l in ps[p]["ledger"]):
                out.append(f"{where}: principle {p} has no CITED or MEASURED source yet")
        for l in item.get("ledger") or []:
            if l not in led:
                out.append(f"{where}: unknown ledger row {l}")
            elif not usable(led[l]):
                out.append(f"{where}: ledger {l} is {led[l]}, not CITED or MEASURED")

    for i, d in enumerate(r["data"]):
        if not d.get("what"):
            out.append(f"data[{i}]: missing 'what'")
        if not (d.get("ledger") or d.get("measured")):
            out.append(f"data[{i}]: give ledger rows or say where it is measured")
        check_refs(f"data[{i}]", d)
    aspects = set()
    for i, d in enumerate(r["decisions"]):
        for k in ("aspect", "choice", "why", "principles"):
            if not d.get(k):
                out.append(f"decisions[{i}]: missing '{k}'")
        aspects.add(d.get("aspect"))
        check_refs(f"decision '{d.get('aspect')}'", d)
    need = ASPECTS.get(r["kind"])
    if need is None:
        out.append(f"kind must be one of {sorted(ASPECTS)}")
    else:
        for a in sorted(need - aspects):
            out.append(f"no decision recorded for: {a}")
    if not r["alternatives"]:
        out.append("alternatives: name at least one form considered and rejected, and why")
    for i, a in enumerate(r["alternatives"]):
        if not a.get("form") or not a.get("why"):
            out.append(f"alternatives[{i}]: needs 'form' and 'why'")
        check_refs(f"alternative '{a.get('form')}'", a)
    for i, c in enumerate(r["colour_maps"] or []):
        if c.get("kind") not in CMAP_KINDS:
            out.append(f"colour_maps[{i}]: kind must be one of {sorted(CMAP_KINDS)}")
        check_refs(f"colour map '{c.get('name')}'", c)
    lay = r["layout"]
    for k in ("journal", "width", "height_mm"):
        if k not in lay:
            out.append(f"layout: missing '{k}'")
    return out


def _refs(item: dict) -> str:
    parts = []
    if item.get("principles"):
        parts.append(", ".join(item["principles"]))
    if item.get("ledger"):
        parts.append("ledger " + ", ".join(item["ledger"]))
    return f" ({'; '.join(parts)})" if parts else ""


def markdown(fig_id: str, lang: str = "en") -> str:
    """The "Why this figure." box: a bold lead-in and a list, which assets/callouts.lua draws as a box."""
    r = load(fig_id)
    lead = {"en": "Why this figure.", "id": "Mengapa gambar ini."}[lang]
    lines = [f"**{lead}** `{r['id']}`", ""]
    lines.append(f"- **Question:** {r['question']}")
    lines.append(f"- **What the reader should see first:** {r['message']}")
    for d in r["data"]:
        lines.append(f"- **Data:** {d['what']}{_refs(d)}")
    for d in r["decisions"]:
        lines.append(f"- **{d['aspect'].capitalize()}:** {d['choice']}. {d['why']}{_refs(d)}")
    for a in r["alternatives"]:
        lines.append(f"- **Rejected:** {a['form']}. {a['why']}{_refs(a)}")
    return "\n".join(lines) + "\n"
