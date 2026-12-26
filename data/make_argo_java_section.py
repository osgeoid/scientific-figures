"""Argo temperature profiles south of Java and Nusa Tenggara, 2020-2024, from Ifremer's Argo ERDDAP.

Usage:
  python data/make_argo_java_section.py

Asks the ERDDAP server for delayed-mode or adjusted profiles in the box 105-115 E, 25-5 S, years 2020-2024,
pressure 0-520 dbar, keeping only values whose temperature and pressure quality flags are 1 ("good"). The
server keeps one value near every 10 dbar (orderByClosest), so the transfer is about 14 MB instead of several
hundred. Each profile is then interpolated to 10, 20, ..., 500 dbar; a level is left empty when the nearest
measurements on either side are more than 25 dbar apart, so no gap is bridged.

Writes data/argo-java-profiles-2020-2024.nc (one row per profile). Argo data: "These data were collected and
made freely available by the International Argo Program and the national programs that contribute to it",
Argo (2000), doi:10.17882/42182 (ledger L108).
"""
import io
import time
import urllib.parse as up
from pathlib import Path

import numpy as np
import pandas as pd
import requests
import xarray as xr

BASE = "https://erddap.ifremer.fr/erddap/tabledap/ArgoFloats.csv?"
COLS = "platform_number,cycle_number,time,latitude,longitude,data_mode,pres_adjusted,temp_adjusted"
LEVELS = np.arange(10, 501, 10)
MAX_GAP = 25.0


def quarter(start, end):
    q = (f"{COLS}&latitude>=-25&latitude<=-5&longitude>=105&longitude<=115&time>={start}&time<{end}"
         '&pres_adjusted<=520&temp_adjusted_qc="1"&pres_adjusted_qc="1"'
         '&orderByClosest("platform_number,cycle_number,pres_adjusted/10")')
    for attempt in range(3):
        r = requests.get(BASE + up.quote(q, safe='=&,()/"'), timeout=300,
                         headers={"User-Agent": "scientific-figures tutorial data script"})
        if r.status_code == 200:
            return pd.read_csv(io.StringIO(r.text), skiprows=[1]), len(r.content)
        if r.status_code == 404:                                   # ERDDAP: no rows match
            return pd.DataFrame(columns=COLS.split(",")), 0
        time.sleep(10 * (attempt + 1))
    r.raise_for_status()


def to_levels(p, t):
    """Linear interpolation to LEVELS, empty where the bracketing measurements are > MAX_GAP apart."""
    order = np.argsort(p)
    p, t = p[order], t[order]
    out = np.interp(LEVELS, p, t, left=np.nan, right=np.nan)
    j = np.searchsorted(p, LEVELS)
    lo, hi = np.clip(j - 1, 0, len(p) - 1), np.clip(j, 0, len(p) - 1)
    exact = np.isin(LEVELS, p)
    out[(p[hi] - p[lo] > MAX_GAP) & ~exact] = np.nan
    return out


frames, total = [], 0
for year in range(2020, 2025):
    for m in (1, 4, 7, 10):
        start = f"{year}-{m:02d}-01"
        end = f"{year + (m == 10)}-{(m % 12) + 3 if m != 10 else 1:02d}-01"
        df, n = quarter(start, end)
        frames.append(df)
        total += n
        print(f"{start}: {len(df)} values, {n / 1e6:.2f} MB")
raw = pd.concat(frames, ignore_index=True)

rows = []
for (wmo, cyc), g in raw.groupby(["platform_number", "cycle_number"]):
    if len(g) < 5:
        continue
    rows.append({"platform": int(wmo), "cycle": int(cyc), "time": pd.Timestamp(g.time.iloc[0]).tz_localize(None),
                 "lat": float(g.latitude.iloc[0]), "lon": float(g.longitude.iloc[0]),
                 "temp": to_levels(g.pres_adjusted.to_numpy(float), g.temp_adjusted.to_numpy(float))})
rows.sort(key=lambda r: r["time"])
ds = xr.Dataset(
    {"temp": (("profile", "pres"), np.array([r["temp"] for r in rows], dtype="float32"),
              {"units": "degC", "long_name": "sea temperature (adjusted, QC flag 1), interpolated"}),
     "lat": ("profile", np.array([r["lat"] for r in rows]), {"units": "degrees_north"}),
     "lon": ("profile", np.array([r["lon"] for r in rows]), {"units": "degrees_east"}),
     "time": ("profile", np.array([r["time"] for r in rows], dtype="datetime64[ns]")),
     "platform": ("profile", np.array([r["platform"] for r in rows], dtype="int32"), {"long_name": "WMO float number"}),
     "cycle": ("profile", np.array([r["cycle"] for r in rows], dtype="int32"))},
    coords={"pres": ("pres", LEVELS, {"units": "dbar", "long_name": "sea pressure"})},
    attrs={"title": "Argo temperature profiles, 105-115 E, 25-5 S, 2020-2024, on 10 dbar levels",
           "source": "Argo GDAC via Ifremer ERDDAP (dataset ArgoFloats), doi:10.17882/42182",
           "acknowledgement": "These data were collected and made freely available by the International Argo "
                              "Program and the national programs that contribute to it.",
           "history": f"made by data/make_argo_java_section.py; {total / 1e6:.1f} MB transferred"})
path = Path(__file__).with_name("argo-java-profiles-2020-2024.nc")
ds.to_netcdf(path, encoding={"temp": {"zlib": True, "complevel": 9}})
print(f"{path.name}: {ds.sizes['profile']} profiles from {len(set(ds.platform.values))} floats, "
      f"{total / 1e6:.1f} MB transferred, {path.stat().st_size / 1e6:.2f} MB written")
