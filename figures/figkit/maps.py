"""Map helpers for the tutorial's figures: coastlines, scale bar, north arrow, latitude and longitude labels.

Coastlines and land come from Natural Earth (public domain, ledger L96) through cartopy, which downloads them
on first use and caches them. Every helper draws in the house style (figures/paper.mplstyle).
"""
from __future__ import annotations

import cartopy.crs as ccrs
import cartopy.feature as cfeature
import numpy as np

PC = ccrs.PlateCarree()
EQUATOR_KM_PER_DEG = 40075.017 / 360          # WGS84 equatorial circumference / 360
INDONESIA = (94, 142, -12, 7)                   # lon_min, lon_max, lat_min, lat_max of the data box
COAST = "#4d4d4d"                               # 8.5:1 contrast with white


def coastline(ax, scale: str = "50m", lw: float = 0.5, color: str = COAST, zorder: float = 3):
    """Natural Earth coastline."""
    ax.add_feature(cfeature.NaturalEarthFeature("physical", "coastline", scale),
                   facecolor="none", edgecolor=color, linewidth=lw, zorder=zorder)


def lat_lon_labels(ax, lons, lats, left: bool = True, bottom: bool = True):
    """Degree labels on the outer edges, as ticks (no grid lines over the data)."""
    ax.set_xticks(lons, crs=PC)
    ax.set_yticks(lats, crs=PC)
    ax.set_xticklabels([f"{x}°E" for x in lons] if bottom else [])
    ax.set_yticklabels([f"{abs(y)}°{'S' if y < 0 else ('N' if y > 0 else '')}" for y in lats] if left else [])
    ax.tick_params(length=2, pad=1.5)


def degrees_for_km(km: float, lat: float = 0.0) -> float:
    """Longitude span of `km` along a parallel at `lat` (spherical approximation on the equatorial radius)."""
    return km / (EQUATOR_KM_PER_DEG * np.cos(np.radians(lat)))


def scale_bar(ax, km: float, lon: float, lat: float, lw: float = 1.0, color: str = "black",
              tick: float = 0.3, gap: float = 0.6):
    """A bar `km` long along the parallel at `lat`, starting at `lon`, labelled underneath.

    `tick` is the half-height of the end ticks and `gap` the distance from the bar to its label, both in
    degrees of latitude; the defaults suit a map of all Indonesia, a regional map needs about a tenth.
    """
    span = degrees_for_km(km, lat)
    ax.plot([lon, lon + span], [lat, lat], transform=PC, color=color, lw=lw, solid_capstyle="butt", zorder=5)
    for x in (lon, lon + span):
        ax.plot([x, x], [lat - tick, lat + tick], transform=PC, color=color, lw=lw * 0.75, zorder=5)
    ax.text(lon + span / 2, lat - gap, f"{km:g} km", transform=PC, ha="center", va="top", zorder=5)
    return span


def north_arrow(ax, lon: float, lat: float, length: float = 2.5, color: str = "black", lw: float = 0.75,
                gap: float = 0.4):
    """An arrow pointing to grid north with an N above it (on Plate Carrée, grid north is true north).

    `length` and `gap` (arrow tip to the N) are in degrees of latitude."""
    ax.plot([lon, lon], [lat, lat + length], transform=PC, color=color, lw=lw, solid_capstyle="butt", zorder=5)
    ax.plot([lon], [lat + length], transform=PC, marker="^", markersize=4, color=color, zorder=5)
    ax.text(lon, lat + length + gap, "N", transform=PC, ha="center", va="bottom", zorder=5)
