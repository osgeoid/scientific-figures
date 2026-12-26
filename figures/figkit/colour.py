"""Colour measurements used by the figure check: CIELAB lightness, colour vision deficiency, contrast.

Everything here is plain numpy, so the check needs no colour package. The formulas and their sources:

- sRGB to linear RGB and relative luminance: WCAG 2.2 (ledger L54), the same sRGB definition.
- Linear RGB to CIE XYZ (D65 white) and XYZ to CIELAB: the standard sRGB and CIE 1976 formulas.
- Lightness L* as the measure of perceptual order and uniformity: Kovesi 2015 (ledger L36).
- Colour vision deficiency: the matrices of Machado, Oliveira and Fernandes 2009 (ledger L53), copied
  from the authors' project page. The source does not say whether they apply to linear or gamma-encoded
  RGB; we apply them to linear RGB, which is the common choice, and say so wherever results are shown.
"""
from __future__ import annotations

import numpy as np

# Machado et al. 2009, Table 1 on the project page: severity 1.0 (dichromacy) and 0.5 (anomalous trichromacy).
MACHADO = {
    ("protan", 1.0): [[0.152286, 1.052583, -0.204868],
                      [0.114503, 0.786281, 0.099216],
                      [-0.003882, -0.048116, 1.051998]],
    ("deutan", 1.0): [[0.367322, 0.860646, -0.227968],
                      [0.280085, 0.672501, 0.047413],
                      [-0.011820, 0.042940, 0.968881]],
    ("tritan", 1.0): [[1.255528, -0.076749, -0.178779],
                      [-0.078411, 0.930809, 0.147602],
                      [0.004733, 0.691367, 0.303900]],
    ("protan", 0.5): [[0.458064, 0.679578, -0.137642],
                      [0.092785, 0.846313, 0.060902],
                      [-0.007494, -0.016807, 1.024301]],
    ("deutan", 0.5): [[0.547494, 0.607765, -0.155259],
                      [0.181692, 0.781742, 0.036566],
                      [-0.010410, 0.027275, 0.983136]],
    ("tritan", 0.5): [[1.017277, 0.027029, -0.044306],
                      [-0.006113, 0.958479, 0.047634],
                      [0.006379, 0.248708, 0.744913]],
}
CVD_KINDS = ("protan", "deutan", "tritan")

# House threshold, no source fixes it: the CIE76 difference the two ends of a diverging map keep in every
# simulated deficiency. 20 separates the ColorBrewer maps flagged colour-blind safe (BrBG, RdBu) from the
# ones that are not (RdYlGn, Spectral); ledger L47 and Chapter 3.
DIVERGING_END_DE = 20.0

# Linear sRGB to XYZ, D65 white (IEC 61966-2-1)
_RGB2XYZ = np.array([[0.4124564, 0.3575761, 0.1804375],
                     [0.2126729, 0.7151522, 0.0721750],
                     [0.0193339, 0.1191920, 0.9503041]])
_WHITE = np.array([0.95047, 1.00000, 1.08883])


def as_rgb(colours) -> np.ndarray:
    """Any matplotlib colour or list of colours (names, hex, tuples, RGBA arrays) as an (n, 3) float array."""
    from matplotlib.colors import to_rgba_array
    arr = np.asarray(colours)
    if arr.dtype.kind == "f" and arr.ndim >= 2 and arr.shape[-1] in (3, 4):
        return np.clip(arr[..., :3].reshape(-1, 3), 0, 1)
    return to_rgba_array(colours)[:, :3]


def to_linear(rgb: np.ndarray) -> np.ndarray:
    rgb = np.asarray(rgb, dtype=float)
    return np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)


def to_srgb(lin: np.ndarray) -> np.ndarray:
    lin = np.clip(np.asarray(lin, dtype=float), 0, 1)
    return np.where(lin <= 0.0031308, lin * 12.92, 1.055 * lin ** (1 / 2.4) - 0.055)


def to_lab(rgb) -> np.ndarray:
    """sRGB in 0-1, shape (..., 3), to CIELAB (L* 0-100), same shape."""
    rgb = np.asarray(rgb, dtype=float)
    xyz = to_linear(rgb) @ _RGB2XYZ.T / _WHITE
    eps, kappa = 216 / 24389, 24389 / 27
    f = np.where(xyz > eps, np.cbrt(xyz), (kappa * xyz + 16) / 116)
    L = 116 * f[..., 1] - 16
    a = 500 * (f[..., 0] - f[..., 1])
    b = 200 * (f[..., 1] - f[..., 2])
    return np.stack([L, a, b], axis=-1)


def lightness(colours) -> np.ndarray:
    """CIELAB L* of each colour."""
    return to_lab(as_rgb(colours))[:, 0]


def delta_e76(c1, c2) -> np.ndarray:
    """CIE76 colour difference: Euclidean distance in CIELAB."""
    return np.linalg.norm(to_lab(as_rgb(c1)) - to_lab(as_rgb(c2)), axis=-1)


def simulate_cvd(rgb, kind: str, severity: float = 1.0) -> np.ndarray:
    """Simulate protan, deutan or tritan vision on sRGB colours (0-1, shape (..., 3)).

    The Machado matrix is applied to linear RGB (our assumption, see the module docstring)."""
    m = np.array(MACHADO[(kind, severity)])
    rgb = np.asarray(rgb, dtype=float)
    return to_srgb(to_linear(rgb[..., :3]) @ m.T)


def luminance(colours) -> np.ndarray:
    """WCAG relative luminance (ledger L54)."""
    lin = to_linear(as_rgb(colours))
    return lin @ np.array([0.2126, 0.7152, 0.0722])


def contrast_ratio(c1, c2) -> float:
    """WCAG contrast ratio between two colours, from 1 to 21 (ledger L54)."""
    l1, l2 = sorted([float(luminance([c1])[0]), float(luminance([c2])[0])], reverse=True)
    return (l1 + 0.05) / (l2 + 0.05)


def cmap_colours(cmap, n: int = 256) -> np.ndarray:
    """n colours sampled evenly along a matplotlib colour map (a name or a Colormap)."""
    import matplotlib as mpl
    cm = mpl.colormaps[cmap] if isinstance(cmap, str) else cmap
    return cm(np.linspace(0, 1, n))[:, :3]


def lightness_profile(cmap, n: int = 256, cvd: str | None = None) -> np.ndarray:
    """L* along a colour map, optionally as seen with a colour vision deficiency."""
    c = cmap_colours(cmap, n)
    if cvd:
        c = simulate_cvd(c, cvd)
    return to_lab(c)[:, 0]


def _monotonic(x: np.ndarray, tol: float) -> tuple[bool, float]:
    """True if x only rises (or only falls), allowing reversals up to tol L* units. Returns the worst reversal."""
    d = np.diff(x)
    sign = np.sign(x[-1] - x[0]) or 1.0
    reversal = float(max(0.0, (-sign * d).max())) if len(d) else 0.0
    # Accumulated reversal: a slow drift backwards counts too, not only a single step
    run = np.maximum.accumulate(sign * x) - sign * x
    worst = max(reversal, float(run.max()))
    return worst <= tol, worst


def assess_cmap(cmap, kind: str, n: int = 256, tol: float = 1.0) -> dict:
    """Measure a colour map against the rule for its kind (ledger L43, L36).

    sequential: L* rises or falls monotonically, in normal vision and in each simulated deficiency;
    diverging:  each half monotonic; in normal vision the two ends within 5 L* of each other (mirrored
                lightness), in each simulated deficiency the two ends at least DIVERGING_END_DE apart;
    cyclic:     the first and last colours equal (CIE76 below 2), L* range reported;
    qualitative: the smallest CIE76 difference between any two colours, in normal and simulated vision.
    tol is the largest reversal of L* accepted, in L* units."""
    out = {"kind": kind, "n": n, "views": {}}
    colours = cmap_colours(cmap, n)
    for view in ("normal",) + CVD_KINDS:
        c = colours if view == "normal" else simulate_cvd(colours, view)
        L = to_lab(c)[:, 0]
        res = {"L_start": round(float(L[0]), 1), "L_end": round(float(L[-1]), 1),
               "L_min": round(float(L.min()), 1), "L_max": round(float(L.max()), 1)}
        if kind == "sequential":
            ok, worst = _monotonic(L, tol)
            res.update(passed=ok, worst_reversal=round(worst, 1))
        elif kind == "diverging":
            # Mirrored lightness (L43) is judged in normal vision; in a simulated deficiency the halves must
            # stay monotonic and the two ends must still look different (the failure of red-green maps).
            h = n // 2
            ok1, w1 = _monotonic(L[:h], tol)
            ok2, w2 = _monotonic(L[h:], tol)
            arms = abs(float(L[0] - L[-1]))
            ends = float(delta_e76(c[:1], c[-1:])[0])
            ok = ok1 and ok2 and (arms <= 5 if view == "normal" else ends >= DIVERGING_END_DE)
            res.update(passed=ok, worst_reversal=round(max(w1, w2), 1), arm_difference=round(arms, 1),
                       end_difference=round(ends, 1))
        elif kind == "cyclic":
            gap = float(delta_e76(c[:1], c[-1:])[0])
            res.update(passed=gap < 2, wrap_difference=round(gap, 1))
        elif kind == "qualitative":
            lab = to_lab(c)
            d = np.linalg.norm(lab[:, None] - lab[None], axis=-1)
            d[np.eye(len(c), dtype=bool)] = np.inf
            res.update(passed=bool(d.min() >= 10), min_difference=round(float(d.min()), 1))
        else:
            raise ValueError(f"unknown colour map kind: {kind}")
        out["views"][view] = res
    out["passed"] = all(v["passed"] for v in out["views"].values())
    return out


def class_separation(colours) -> dict:
    """Smallest L* step and smallest CIE76 difference between neighbouring classes, per view."""
    colours = as_rgb(colours)
    res = {}
    for view in ("normal",) + CVD_KINDS:
        c = colours if view == "normal" else simulate_cvd(colours, view)
        lab = to_lab(c)
        res[view] = {"min_L_step": round(float(np.abs(np.diff(lab[:, 0])).min()), 1),
                     "min_dE76": round(float(np.linalg.norm(np.diff(lab, axis=0), axis=1).min()), 1)}
    return res
